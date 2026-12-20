# -*- coding: utf-8 -*-
"""Âm thanh cho một trận: giọng dẫn chuyện (nữ), tướng hô lệnh, quân reo hò, tiếng trận tổng hợp bằng code,
trống trận, nhạc nền ngũ cung; tự hạ tiếng trận khi có lời dẫn; master −14 LUFS / −1,5 dBTP.

Giọng đọc: VieNeu-TTS v3 Turbo (offline, Apache-2.0) – cùng bộ giọng với repo video-youtube.
Tiếng động và nhạc: tổng hợp từ số liệu trận do engine ghi lại (out/<id>_events.json), không dùng mẫu có bản quyền.

  python -m engine.audio voice battles/T21_bach_dang_938.json      # sinh giọng, căn lại thời lượng phụ đề
  python -m engine.audio mix   battles/T21_bach_dang_938.json      # trộn tiếng với video đã render -> *_final.mp4
"""
import argparse, glob, json, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR = 48000
NARRATOR = "Ngọc Linh"                       # giọng nữ dẫn chuyện của series
CROWD = {"A": ["Hải Đăng", "Xuân Vĩnh", "Quang Sơn", "Phạm Tuyên", "Thanh Bình", "Quốc Tuấn"],
         "B": ["Thái Sơn", "Đức Trí", "Minh Triết", "Adam", "Minh Đức"]}
VIENEU_PY = os.path.expanduser(os.environ.get("VIENEU_PY", "~/.vieneu-tts/venv/bin/python"))


def vieneu_script():
    cands = glob.glob(os.path.expanduser("~/.claude/skills/**/vieneu-tts/scripts/vieneu_tts.py"), recursive=True)
    cands += glob.glob("/root/.claude/skills/**/vieneu-tts/scripts/vieneu_tts.py", recursive=True)
    if os.environ.get("VIENEU_SCRIPT"):
        cands.insert(0, os.environ["VIENEU_SCRIPT"])
    if not cands:
        sys.exit("Không tìm thấy vieneu_tts.py: đặt biến VIENEU_SCRIPT tới scripts/vieneu_tts.py của skill vieneu-tts")
    return cands[0]


def out_dir(script):
    d = os.path.join(ROOT, "out", script["id"] + "_audio")
    os.makedirs(d, exist_ok=True)
    return d


# ======================================================================= giọng
def synth_lines(lines, odir, extra=()):
    p = os.path.join(odir, "lines.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(lines, f, ensure_ascii=False, indent=1)
    cmd = [VIENEU_PY, vieneu_script(), "lines", p, os.path.join(odir, "voices"), "--retries", "2", *extra]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode not in (0, 2):
        print(r.stderr[-2000:]); sys.exit("VieNeu lỗi")
    with open(os.path.join(odir, "voices", "dur.json"), encoding="utf-8") as f:
        return json.load(f)


def cmd_voice(path):
    with open(path, encoding="utf-8") as f:
        sc = json.load(f)
    odir = out_dir(sc)
    subs = sorted(sc.get("subs", []), key=lambda s: s["t"])
    shouts = sc.get("shouts", [])
    lines = []
    for i, s in enumerate(subs):
        s["vid"] = f"N{i:02d}"
        lines.append({"id": s["vid"], "text": s["text"], "voice": sc.get("narrator", NARRATOR), "speed": s.get("speed", 1.0)})
    for j, h in enumerate(shouts):
        h["vid"] = f"S{j:02d}"
        if h.get("crowd"):
            for k, v in enumerate(CROWD[h["crowd"]][: h.get("n", 5)]):
                lines.append({"id": f"{h['vid']}_{k}", "text": h["text"], "voice": v, "speed": 1.08})
        else:
            lines.append({"id": h["vid"], "text": h["text"], "voice": h["voice"], "speed": h.get("speed", 1.05)})
    dur = synth_lines(lines, odir)
    # lời dẫn quá dài so với khoảng trống tới câu sau: đọc nhanh hơn (tối đa 1,18 lần), còn thừa thì lùi câu sau
    redo = []
    for a, b in zip(subs, subs[1:]):
        gap = b["t"] - a["t"] - 0.35
        if dur[a["vid"]] > gap and a.get("speed", 1.0) < 1.18:
            a["speed"] = round(min(1.18, dur[a["vid"]] / max(0.5, gap) * 1.02), 3)
            redo.append({"id": a["vid"], "text": a["text"], "voice": sc.get("narrator", NARRATOR), "speed": a["speed"]})
    if redo:
        dur.update(synth_lines(redo, odir))
    for a, b in zip(subs, subs[1:]):
        end = a["t"] + dur[a["vid"]] + 0.35
        if end > b["t"]:
            b["t"] = round(end, 2)
    for s in subs:
        s["dur"] = round(dur[s["vid"]] + 0.6, 2)
    for h in shouts:
        key = h["vid"] if not h.get("crowd") else h["vid"] + "_0"
        h["dur"] = round(dur.get(key, 1.0) + 0.5, 2)
    sc["subs"] = subs
    sc["narrator"] = sc.get("narrator", NARRATOR)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sc, f, ensure_ascii=False, indent=1)
    qa = json.load(open(os.path.join(odir, "voices", "qa_report.json"), encoding="utf-8"))
    print(f"giọng: {len(lines)} câu, QA {qa['status']}; phụ đề đã căn theo giọng -> {path}")


# ======================================================================= tổng hợp tiếng
rng = np.random.default_rng(7)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def noise(n):
    return rng.standard_normal(n)


class Bus:
    def __init__(self, n):
        self.x = np.zeros((n, 2), np.float32)

    def add(self, sig, t, gain=1.0, pan=0.0):
        i = int(t * SR)
        if i >= len(self.x) or i + len(sig) <= 0:
            return
        if i < 0:
            sig = sig[-i:]; i = 0
        sig = sig[: len(self.x) - i]
        pan = float(np.clip(pan, -1, 1))
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        self.x[i:i + len(sig), 0] += sig * gain * l
        self.x[i:i + len(sig), 1] += sig * gain * r


def s_drum(big=1.0):          # trống trận: thân gỗ trầm, mặt da căng
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 58 * big ** -0.3 + 45 * np.exp(-t * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.32)
    skin = bp(noise(n), 120, 900) * env(n, 0.001, 0.05) * 0.5
    return (body + skin) * 0.9


def s_clash():                # gươm đao chạm nhau
    n = int(0.45 * SR); t = np.arange(n) / SR
    fs = rng.uniform(1800, 2600) * np.array([1, 1.47, 2.09, 2.73, 3.41])
    x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * rng.uniform(9, 22)) / (k + 1) for k, f in enumerate(fs))
    x += hp(noise(n), 2500) * env(n, 0.0015, 0.014) * 1.0
    return x * 0.45


def s_thud():                 # khiên gỗ, đòn trúng
    n = int(0.25 * SR)
    return lp(noise(n), 400) * env(n, 0.001, 0.05) * 1.2


def s_whoosh():               # tên bay
    n = int(0.55 * SR); t = np.arange(n) / SR
    x = noise(n)
    fc = 3200 - 2200 * t / t[-1]
    out = np.zeros(n)
    for a in range(0, n, 2400):           # quét tần số theo khúc
        b = min(n, a + 2400)
        f = fc[(a + b) // 2]
        out[a:b] = bp(x[a:b], f * 0.7, min(f * 1.4, 20000))
    w = np.sin(np.pi * t / t[-1]) ** 2
    return out * w * 0.35


def s_shot():                 # súng hỏa mai
    n = int(0.9 * SR)
    crack = hp(noise(n), 1200) * env(n, 0.0015, 0.01) * 1.6
    body = lp(noise(n), 900) * env(n, 0.002, 0.18) * 1.4
    return crack + body


def s_cannon():               # đại bác
    n = int(2.6 * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (38 + 30 * np.exp(-t * 6)) * t) * env(n, 0.003, 0.6) * 1.4
    rumble = lp(noise(n), 220, 4) * env(n, 0.01, 0.9) * 2.2
    crack = hp(noise(n), 900) * env(n, 0.002, 0.025)
    return boom + rumble + crack


def s_splash():
    n = int(0.9 * SR)
    x = bp(noise(n), 300, 5000) * env(n, 0.005, 0.18)
    t = np.arange(n) / SR
    for _ in range(6):        # bọt nước
        f0 = rng.uniform(500, 1400); t0 = rng.uniform(0.05, 0.5)
        m = t > t0
        x[m] += np.sin(2 * np.pi * f0 * (1 + 2 * (t[m] - t0)) * (t[m] - t0)) * np.exp(-(t[m] - t0) * 40) * 0.25
    return x * 0.7


def s_elephant():             # voi rống: kèn đồng xé, rung
    n = int(1.6 * SR); t = np.arange(n) / SR
    f = 420 + 260 * np.sin(np.pi * np.minimum(1, t / 0.9)) + 18 * np.sin(2 * np.pi * 9 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 14))
    x = bp(saw, 500, 3200) + 0.4 * bp(saw, 1800, 2600)
    x *= env(n, 0.08, 0.9) * (1 + 0.3 * np.sin(2 * np.pi * 23 * t))
    return np.tanh(x * 1.6) * 0.5


def s_horn():                 # tù và lệnh xuất quân
    n = int(2.4 * SR); t = np.arange(n) / SR
    f = 98 + 6 * np.minimum(1, t / 0.4)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 10))
    x = lp(x, 1400) * np.minimum(1, t / 0.35) * np.minimum(1, (t[-1] - t) / 0.5)
    return np.tanh(x * 1.2) * 0.5


def s_gallop():               # vó ngựa (3 nhịp)
    n = int(0.42 * SR); x = np.zeros(n)
    for k, d in enumerate((0, 0.09, 0.17)):
        i = int(d * SR); m = int(0.08 * SR)
        x[i:i + m] += lp(noise(m), 300) * env(m, 0.001, 0.02) * (1.0 if k == 2 else 0.7)
    return x


def movavg(x, k):
    """trung bình trượt nhanh (tổng tích lũy), cùng độ dài, căn giữa."""
    if k <= 1:
        return x
    c = np.cumsum(np.concatenate([np.zeros(k // 2 + 1), x, np.full(k - k // 2, x[-1] if len(x) else 0.0)]))
    return (c[k:k + len(x)] - c[:len(x)]) / k


def bed_from(frames, col, n, smooth_s=0.4, scale=1.0):
    """chuyển một cột thống kê khung hình thành đường bao biên độ mượt theo mẫu."""
    if not frames:
        return np.zeros(n)
    tt = np.array([f[0] for f in frames]); vv = np.array([f[col] for f in frames], float) * scale
    e = np.interp(np.arange(n) / SR, tt, vv)
    return movavg(e, int(smooth_s * SR))


def pentatonic_pad(n, root=146.83, swell=None):
    """nền nhạc ngũ cung: dây trầm + tiếng sáo xa (thang Bắc: Re–Fa–Sol–La–Do)."""
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, (r, g) in enumerate(((1, 0.5), (1.5, 0.3), (2, 0.25), (3, 0.12))):
        f = root * r
        x += g * np.sin(2 * np.pi * f * t + 0.4 * np.sin(2 * np.pi * 0.11 * (k + 1) * t))
    x = lp(x, 1200) * 0.25
    scale = [1, 1.2, 1.333, 1.5, 1.778, 2]
    step = 2.6
    for i in range(int(n / SR / step)):
        f = root * 2 * scale[int(rng.integers(0, len(scale)))]
        m = int(step * 1.6 * SR); a = int(i * step * SR)
        tt = np.arange(m) / SR
        note = np.sin(2 * np.pi * f * tt + 0.012 * np.sin(2 * np.pi * 5.2 * tt) * f / 50)
        note += 0.15 * bp(noise(m), f * 0.9, f * 1.3)
        note *= np.minimum(1, tt / 0.25) * np.exp(-tt / 1.6) * 0.18
        x[a:a + m] += note[: max(0, min(m, n - a))]
    if swell is not None:
        x *= swell
    return x


def place_voice(bus, path, t, gain=1.0, pan=0.0, pitch=1.0, reverb=0.0):
    y, sr = sf.read(path)
    if y.ndim > 1:
        y = y.mean(1)
    if sr != SR:
        y = resample_poly(y, SR, sr)
    if pitch != 1.0:
        up, down = int(round(100 / pitch)), 100
        y = resample_poly(y, up, down)
    if reverb > 0:
        out = np.concatenate([y, np.zeros(int(0.6 * SR))])
        for d, a in ((0.043, 0.5), (0.089, 0.35), (0.147, 0.25), (0.231, 0.15), (0.337, 0.08)):
            k = int(d * SR); out[k:k + len(y)] += a * reverb * lp(y, 3500)
        y = out
    bus.add(y.astype(np.float32), t, gain, pan)
    return len(y) / SR


def cmd_mix(path, video=None):
    with open(path, encoding="utf-8") as f:
        sc = json.load(f)
    odir = out_dir(sc)
    vid = video or os.path.join(ROOT, "out", os.path.splitext(os.path.basename(path))[0] + ".mp4")
    evp = vid.replace(".mp4", "") + "_events.json"
    if not os.path.exists(evp):
        sys.exit(f"Thiếu {evp}: hãy render video trước (python -m engine.render {path})")
    log = json.load(open(evp, encoding="utf-8"))
    v3 = bool(log.get("camera_v3"))
    if v3 and sc.get("id")=="T21_cinematic20":
        from .audio_v3 import validate_cues
        status = validate_cues(sc, os.path.join(odir,"voices"))
        print("T21 V3 preview only, listening QA:", status)
    dur = sc["duration"]
    n = int(dur * SR)
    fr = log["frames"]
    camx = lambda t: np.interp(t, [f[0] for f in fr], [f[8] for f in fr])
    zoom = lambda t: np.interp(t, [f[0] for f in fr], [f[9] for f in fr])

    def pan_of(t, x):
        return float(np.clip((x - camx(t)) * zoom(t) / 60.0, -0.9, 0.9))

    voice, shout, sfx, bed, music = Bus(n), Bus(n), Bus(n), Bus(n), Bus(n)
    vdir = os.path.join(odir, "voices")
    # --- giọng dẫn chuyện
    for s in sc.get("subs", []):
        p = os.path.join(vdir, s.get("vid", "") + ".wav")
        if s.get("vid") and os.path.exists(p):
            place_voice(voice, p, s["t"] + 0.1, 1.0, 0.0)
    # --- tướng hô, quân reo
    for h in sc.get("shouts", []):
        if h.get("crowd"):
            for k in range(h.get("n", 5)):
                p = os.path.join(vdir, f"{h['vid']}_{k}.wav")
                if os.path.exists(p):
                    place_voice(shout, p, h["t"] + rng.uniform(0, 0.28), 0.55, rng.uniform(-0.7, 0.7),
                                pitch=rng.uniform(0.92, 1.06), reverb=0.9)
            m = int(1.6 * SR)    # tiếng gầm của đám đông phía sau
            roar = bp(noise(m), 250, 1400) * np.sin(np.pi * np.arange(m) / m) ** 1.5
            shout.add(roar * 0.35, h["t"], 1.0, 0.0)
        else:
            p = os.path.join(vdir, h["vid"] + ".wav")
            if os.path.exists(p):
                place_voice(shout, p, h["t"], 1.1, h.get("pan", 0.0), pitch=h.get("pitch", 1.0), reverb=0.35)
    # --- sự kiện có vị trí
    bank = {k: [f() for _ in range(6)] for k, f in (("clash", s_clash), ("arrow", s_whoosh), ("shot", s_shot), ("splash", s_splash))}
    last = {}
    for ev in log["events"]:
        t, k = ev[0], ev[1]
        if k == "order":
            typ, kind, team = ev[2], ev[3], ev[4]
            if typ == "charge" and kind.startswith("elephant"):
                for d in (0.0, 1.4):
                    sfx.add(s_elephant(), t + d + rng.uniform(0, 0.3), 0.9, rng.uniform(-0.5, 0.5))
            if typ in ("charge", "move") and team == "A" and kind not in ("flag",) and t - last.get("horn", -99) > 8:
                sfx.add(s_horn(), t, 0.6, -0.2); last["horn"] = t
            continue
        x, z = ev[2], ev[3]
        near = float(np.clip(1.2 - z / 60.0, 0.3, 1.0))
        gap = {"arrow": 0.03, "shot": 0.05, "splash": 0.15, "cannon": 0.2, "impact": 0.1}.get(k, 0.05)
        if t - last.get(k, -99) < gap:      # gộp các tiếng trùng nhau quá dày
            continue
        last[k] = t
        p = pan_of(t, x)
        if k == "arrow":
            sfx.add(bank["arrow"][int(rng.integers(6))], t, 0.35 * near, p)
        elif k == "shot":
            sfx.add(bank["shot"][int(rng.integers(6))], t, 0.55 * near, p)
        elif k == "cannon":
            sfx.add(s_cannon(), t, 0.9, p)
        elif k == "splash":
            if v3:
                # Low body, spray and timber on contact. Avoid repeating tonal bubbles.
                length = int(.72 * SR)
                spray = bp(noise(length), 380, 4100) * env(length, .018, .15)
                swell = lp(noise(length), 320) * env(length, .007, .23)
                sfx.add(.26 * spray + .86 * swell, t, .29 * near, p)
                sfx.add(s_thud(), t, .59 * near, p)
            else:
                sfx.add(bank["splash"][int(rng.integers(6))], t, 0.5 * near, p)
        elif k == "impact":
            sfx.add(s_thud(), t, 0.6 * near, p)
    # --- tiếng cận chiến theo mật độ người đang đánh
    melee = bed_from(fr, 2, n, 0.3)
    t = 0.0
    while t < dur:
        m = float(melee[min(n - 1, int(t * SR))])
        rate = min(14.0, m / 12.0)
        if rate > 0.2:
            sfx.add(bank["clash"][int(rng.integers(6))], t, 0.30 * min(1.0, 0.4 + m / 300), rng.uniform(-0.8, 0.8))
            if rng.random() < 0.5:
                sfx.add(s_thud(), t + 0.03, 0.25, rng.uniform(-0.8, 0.8))
            t += rng.exponential(1.0 / rate)
        else:
            t += 0.1
    # --- vó ngựa, bước chân
    cav = bed_from(fr, 3, n, 0.5)
    t = 0.0
    while t < dur:
        c = float(cav[min(n - 1, int(t * SR))])
        if c > 0.5:
            sfx.add(s_gallop(), t, 0.35 * min(1.0, c / 15), rng.uniform(-0.6, 0.6))
        t += 0.38 + rng.uniform(-0.05, 0.05)
    # --- các lớp nền
    march = bed_from(fr, 1, n, 0.6)
    melee_bed = bed_from(fr, 2, n, 0.8)
    fire = bed_from(fr, 6, n, 1.0)
    water = log.get("preset", "").startswith(("river", "sea", "swamp"))
    roar = bp(noise(n), 220, 1600) * (np.clip(melee_bed / 250, 0, 1.0) * 0.5)
    roar *= 1 + 0.3 * np.sin(2 * np.pi * 0.37 * np.arange(n) / SR)
    steps = lp(noise(n), 160) * np.clip(march / 200, 0, 1) * 1.8 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 1.9 * np.arange(n) / SR)))
    crackle = np.zeros(n)
    idx = rng.integers(0, n, int(dur * 220))
    crackle[idx] = rng.uniform(-1, 1, len(idx))
    crackle = lp(hp(crackle, 1500), 7000) * 1.5 + lp(noise(n), 500) * 0.6
    crackle *= np.clip(fire / 40, 0, 1.0)
    wind = lp(noise(n), 350) * 0.25 * (1 + 0.5 * np.sin(2 * np.pi * 0.07 * np.arange(n) / SR))
    if v3:
        crackle *= .3
        wind *= .58
    amb = roar + steps + crackle + wind
    if water:
        amb += lp(noise(n), 700) * (.23 if v3 else .35) * (1 + 0.4 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR))
    for ch in (0, 1):
        bed.x[:, ch] += (amb if ch == 0 else np.roll(amb, 311)).astype(np.float32)
    # --- trống trận: nổi lên khi có lệnh tiến quân đầu tiên
    starts = [e[0] for e in log["events"] if e[1] == "order" and e[2] in ("move", "charge", "advance")]
    t0 = min(starts) if starts else dur * 0.2
    inten = np.clip(bed_from(fr, 2, n, 2.0) / 200 + bed_from(fr, 1, n, 2.0) / 400, 0.15, 1.0)
    if v3 and water:
        # A naval battle has little infantry movement. Use oars and fire instead.
        inten = np.maximum(inten, np.clip(.22 + bed_from(fr, 5, n, .6) / 55 + fire / 250, .22, .92))
    beat = 60 / 96
    pattern = [1.0, 0.0, 0.6, 0.0, 1.0, 0.4, 0.6, 0.4]
    t, i = t0, 0
    while t < dur - 4:
        a = pattern[i % 8] * float(inten[min(n - 1, int(t * SR))])
        if a > 0:
            music.add(s_drum(1.0 + 0.4 * (i % 8 == 0)), t, 0.55 * a, -0.15 if i % 2 else 0.15)
        t += beat / 2; i += 1
    # --- nền ngũ cung: nhẹ lúc đầu, lặng khi giao chiến, dâng lên ở tiêu đề cuối
    end_t = (sc.get("titles") or [{"t": dur - 6}])[-1]["t"]
    tt = np.arange(n) / SR
    sw = 0.8 * np.clip(1 - (tt - t0) / 3, 0.25, 1) + 0.9 * np.clip((tt - end_t + 1) / 2, 0, 1)
    pad = pentatonic_pad(n, swell=sw)
    if v3:
        pad *= .60
        if water and dur > 5:
            music.add(s_drum(1.45), end_t, .56, 0)
    music.x[:, 0] += pad.astype(np.float32); music.x[:, 1] += np.roll(pad, 240).astype(np.float32)
    # --- nhường chỗ cho lời dẫn: tính đường bao giọng, hạ các lớp khác ~9 dB
    v = np.abs(voice.x[:, 0]) + np.abs(voice.x[:, 1])
    k = int(0.05 * SR)
    ve = movavg(v, k)
    gate = (ve > 0.01).astype(float)
    rel = int(0.45 * SR)
    gate = movavg(gate, rel)
    duck = 10 ** (-14 * np.clip(gate * 1.6, 0, 1) / 20)
    duck_sh = 10 ** (-4 * np.clip(gate * 1.6, 0, 1) / 20)
    mix = voice.x * 1.25 + shout.x * duck_sh[:, None] * 0.9 + (sfx.x * 0.8 + bed.x * 0.35 + music.x * 0.6) * duck[:, None]
    fade = np.ones(n)
    fl = int(1.2 * SR)
    fade[-fl:] = np.linspace(1, 0, fl)
    mix *= fade[:, None]
    # bỏ dải siêu cao và làm tròn các cú gõ quá gắt (AAC làm vọt đỉnh với xung nhọn)
    sos = butter(4, 15000, "low", fs=SR, output="sos")
    mix = np.stack([sosfiltfilt(sos, mix[:, c]) for c in (0, 1)], 1)
    mix /= max(1e-6, np.abs(mix).max()) / 0.8
    raw = os.path.join(odir, "mix_raw.wav")
    sf.write(raw, mix.astype(np.float32), SR, subtype="FLOAT")
    # stem để chỉnh sau
    for name, b in (("voice", voice), ("shout", shout), ("sfx", sfx), ("bed", bed), ("music", music)):
        sf.write(os.path.join(odir, f"stem_{name}.wav"), np.clip(b.x, -1, 1), SR, subtype="PCM_16")
    master = os.path.join(odir, "master.wav")
    # nén nhẹ + chặn đỉnh trước khi chuẩn hóa, để tiếng đại bác không vọt quá −1,5 dBTP sau khi mã hóa AAC
    pre = "acompressor=threshold=-20dB:ratio=3:attack=5:release=150:makeup=2,alimiter=limit=0.5:attack=1:release=60:level=false,"
    m1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", pre + "loudnorm=I=-14:TP=-2:LRA=11:print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(m1[m1.rindex("{"):m1.rindex("}") + 1])
    af = pre + (f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
                ",alimiter=limit=0.7:attack=1:release=40:level=false")   # chặn đỉnh cuối −3 dBFS: chừa chỗ cho AAC
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", str(SR), master], check=True)
    final = vid.replace(".mp4", "") + "_final.mp4"
    gain_db = 0.0
    lo, hi = None, 0.0                 # tìm gain lớn nhất mà đỉnh sau AAC vẫn ≤ −1,5 dBTP
    for _ in range(6):
        src = master
        if gain_db:
            src = os.path.join(odir, "master_trim.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-af", f"volume={gain_db}dB", src], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
                        "-metadata", "comment=Giọng đọc tạo bằng AI (VieNeu-TTS)", final], check=True)
        m2 = subprocess.run(["ffmpeg", "-hide_banner", "-i", final, "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
        j2 = json.loads(m2[m2.rindex("{"):m2.rindex("}") + 1])
        tp = float(j2["input_tp"])
        print(f"  vòng chỉnh đỉnh: gain {gain_db:+.2f} dB -> {j2['input_i']} LUFS, {tp} dBTP")
        if tp <= -1.5:
            lo = gain_db
            if tp > -2.2 or hi - gain_db < 0.15:
                break
            gain_db = (gain_db + hi) / 2
        else:
            hi = gain_db
            gain_db = (lo + gain_db) / 2 if lo is not None else gain_db - (tp + 1.6)
    if lo is not None and lo != gain_db:      # lần thử cuối vượt đỉnh: quay lại mức an toàn gần nhất
        src = os.path.join(odir, "master_trim.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-af", f"volume={lo}dB", src], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
                        "-metadata", "comment=Giọng đọc tạo bằng AI (VieNeu-TTS)", final], check=True)
        m2 = subprocess.run(["ffmpeg", "-hide_banner", "-i", final, "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
        j2 = json.loads(m2[m2.rindex("{"):m2.rindex("}") + 1])
    print(f"xong: {final}  loudness {j2['input_i']} LUFS, true peak {j2['input_tp']} dBTP")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["voice", "mix"])
    ap.add_argument("script")
    ap.add_argument("--video")
    a = ap.parse_args()
    if a.cmd == "voice":
        cmd_voice(a.script)
    else:
        cmd_mix(a.script, a.video)


if __name__ == "__main__":
    main()
