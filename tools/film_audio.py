# -*- coding: utf-8 -*-
"""Âm thanh cho bộ ráp phim (tools/film_build.py): trộn từng đoạn (segment) rồi nối, master −14 LUFS / ≤ −1,5 dBTP.

Dùng lại các hàm tổng hợp của engine/audio.py (Bus, s_clash, s_whoosh, s_shot, s_cannon, s_splash, s_thud, s_elephant,
s_horn, s_gallop, s_drum, bed_from, pentatonic_pad, bp/lp/hp, noise, movavg) – không sửa engine/audio.py.
Phần đọc nhật ký trận (event log) chép theo logic engine/audio.cmd_mix, đổi sang mốc thời gian của từng đoạn.

Vì phim dài 35–60 phút, không giữ cả phim trong RAM: mỗi đoạn trộn ra một WAV float (có đuôi 0,5 s để hòa nền sang
đoạn sau), rồi ghép tuần tự bằng soundfile; loudnorm hai lượt và đo đỉnh trên AAC cuối bằng ffmpeg.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from engine import audio as EA  # noqa: E402

SR = EA.SR
XF = 0.5                     # giây đuôi nền hòa sang đoạn sau
QA_SR = 16000                # rãnh giọng riêng (mono) để QA phụ đề
AUDIO_VERSION = "film_audio/1"
AI_LABEL = "Giọng đọc tạo bằng AI (VieNeu-TTS)"
PRE_CHAIN = "acompressor=threshold=-20dB:ratio=3:attack=5:release=150:makeup=2,alimiter=limit=0.5:attack=1:release=60:level=false,"
WATER = ("river", "river_estuary", "sea", "swamp")


def db(x):
    return 10 ** (x / 20.0)


def rms_db(x, gate=-60.0):
    x = np.asarray(x, np.float64)
    if x.size == 0:
        return -120.0
    k = max(1, int(0.02 * SR))
    m = len(x) // k
    if m == 0:
        return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    fr = np.sqrt(np.mean(x[: m * k].reshape(m, k) ** 2, axis=1) + 1e-20)
    act = fr[20 * np.log10(fr) > gate]
    if act.size == 0:
        return -120.0
    return float(20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-12))


def norm_to(x, target_db, gate=-60.0):
    r = rms_db(x, gate)
    if r < -100:
        return x
    return x * db(target_db - r)


# ======================================================================= hướng âm thanh cảnh
def ambience_spec(audio_direction, preset, battle=False):
    t = (audio_direction or "").lower()
    has = lambda *ws: any(w in t for w in ws)
    spec = {
        "water": preset in WATER or has("nước", "sông", "sóng", "mái chèo", "thủy triều", "biển", "triều"),
        "wind": has("gió") or preset in ("mountain_pass", "steppe", "plain", "fortress", "sea"),
        "birds": has("chim") or preset in ("forest", "village"),
        "fire": has("lửa", "củi", "đuốc") or preset == "camp",
        "crowd": has("đám đông", "chợ", "dân làng", "reo", "hò", "quân reo", "ồn") or preset in ("city", "camp"),
        "room": preset in ("palace", "temple"),
        "drum": has("trống"),
        "music": not has("im nhạc", "không nhạc", "tắt nhạc", "lặng nhạc"),
        "music_duck_dialog": has("nhạc ngừng", "âm nhạc ngừng", "ngừng nhạc", "nhạc rút"),
        "music_level": -34.0 if has("thưa", "tiết chế", "nhỏ", "thấp", "rất nhẹ", "lặng") else
                       (-27.0 if has("dâng", "mạnh", "hùng", "lên cao") else -30.5),
        "battle": battle,
    }
    if battle:
        spec["music_level"] = min(spec["music_level"], -32.0)
    return spec


def _rng(seed):
    return np.random.default_rng(int(seed) % (2 ** 32))


def ambience_layers(spec, n, seed):
    """nền không trận: nước, gió, chim, lửa, tiếng người, phòng; trả về mảng stereo (n, 2) float32."""
    rng = _rng(seed)
    tt = np.arange(n) / SR
    noise = lambda: rng.standard_normal(n)
    L = np.zeros(n); R = np.zeros(n)

    def add(sig, level_db, width=311):
        nonlocal L, R
        s = norm_to(sig, level_db, gate=-200)
        L += s; R += np.roll(s, width)
    if spec["water"]:
        add(EA.lp(noise(), 700) * (1 + 0.4 * np.sin(2 * np.pi * 0.13 * tt + rng.uniform(0, 6))), -37)
        lap = EA.bp(noise(), 300, 2200) * np.clip(np.sin(2 * np.pi * 0.21 * tt + rng.uniform(0, 6)), 0, 1) ** 3
        add(lap, -44, 97)
    if spec["wind"]:
        add(EA.lp(noise(), 350) * (1 + 0.5 * np.sin(2 * np.pi * 0.07 * tt + rng.uniform(0, 6))), -39, 523)
    if spec["room"]:
        add(EA.lp(noise(), 180), -50)
    if spec["crowd"]:
        add(EA.bp(noise(), 250, 1400) * (1 + 0.3 * np.sin(2 * np.pi * 0.37 * tt)), -43, 701)
    if spec["fire"]:
        c = np.zeros(n)
        idx = rng.integers(0, n, max(1, int(n / SR * 160)))
        c[idx] = rng.uniform(-1, 1, len(idx))
        add(EA.lp(EA.hp(c, 1500), 7000) + EA.lp(noise(), 500) * 0.3, -44, 151)
    if spec["birds"]:
        b = np.zeros(n)
        t = rng.uniform(0.5, 4.0)
        while t < n / SR - 1:
            m = int(rng.uniform(0.08, 0.22) * SR)
            f0 = rng.uniform(2600, 4800)
            k = np.arange(m) / SR
            chirp = np.sin(2 * np.pi * (f0 * k + rng.uniform(-1, 1) * 9000 * k ** 2)) * np.sin(np.pi * k / k[-1]) ** 2
            for rep in range(int(rng.integers(1, 4))):
                a = int((t + rep * 0.16) * SR)
                b[a:a + m] += chirp[: max(0, min(m, n - a))] * rng.uniform(0.4, 1.0)
            t += rng.exponential(3.5) + 0.8
        add(b, -46, 41)
    return np.stack([L, R], 1).astype(np.float32)


def music_layers(spec, n, seed, swell_in=1.5):
    """nhạc nền ngũ cung (engine/audio.pentatonic_pad) và trống thấp nếu hướng âm thanh có 'trống'."""
    if not spec["music"] and not spec["drum"]:
        return np.zeros((n, 2), np.float32)
    EA.rng = _rng(seed + 17)
    tt = np.arange(n) / SR
    out = np.zeros((n, 2), np.float32)
    if spec["music"]:
        sw = np.clip(tt / max(0.1, swell_in), 0, 1)
        pad = EA.pentatonic_pad(n, swell=sw)
        pad = norm_to(pad, spec["music_level"], gate=-200)
        out[:, 0] += pad.astype(np.float32); out[:, 1] += np.roll(pad, 240).astype(np.float32)
    if spec["drum"]:
        bus = EA.Bus(n)
        beat = 60 / 60.0
        t, i = 2.0, 0
        while t < n / SR - 1.5:
            bus.add(EA.s_drum(1.2), t, 0.16 if i % 4 == 0 else 0.08, -0.1 if i % 2 else 0.1)
            t += beat * 2; i += 1
        out += bus.x
    return out


# ======================================================================= trận: theo nhật ký sự kiện
def load_event_log(path, seg_dur, plan_start_s=0.0):
    """đọc nhật ký trận (dạng engine.render: frames [[t, mv, me, cav, el, bo, fl, alive, camx, zoom]], events [[t, kind, ...]]).
    Mốc thời gian quy về giây tính từ đầu đoạn: dùng khóa start_s/start_ms/time_base_ms nếu có; nếu mốc vượt độ dài đoạn
    thì coi là mốc theo trận và trừ plan_start_s."""
    with open(path, encoding="utf-8") as f:
        log = json.load(f)
    off = 0.0
    for k, scale in (("start_s", 1.0), ("t0", 1.0), ("start_ms", 0.001), ("time_base_ms", 0.001)):
        if isinstance(log.get(k), (int, float)):
            off = float(log[k]) * scale
            break
    fr = log.get("frames") or []
    if not off and fr and fr[-1][0] > seg_dur + 1.0 and plan_start_s > 0:
        off = plan_start_s
    if off:
        log["frames"] = [[f[0] - off] + list(f[1:]) for f in fr]
        log["events"] = [[e[0] - off] + list(e[1:]) for e in log.get("events", [])]
    return log


def battle_layers(log, n, seed):
    """SFX + nền + trống theo nhật ký trận (chép theo engine/audio.cmd_mix). Trả về (sfx, bed, drums) stereo."""
    EA.rng = _rng(seed)
    rng = EA.rng
    dur = n / SR
    v3 = bool(log.get("camera_v3"))
    fr = [f for f in (log.get("frames") or []) if len(f) >= 10]
    sfx, bed, music = EA.Bus(n), EA.Bus(n), EA.Bus(n)
    if fr:
        tf = [f[0] for f in fr]
        camx = lambda t: np.interp(t, tf, [f[8] for f in fr])
        zoom = lambda t: np.interp(t, tf, [f[9] for f in fr])
    else:
        camx = lambda t: 0.0
        zoom = lambda t: 1.0
    pan_of = lambda t, x: float(np.clip((x - camx(t)) * zoom(t) / 60.0, -0.9, 0.9))
    bank = {k: [f() for _ in range(6)] for k, f in (("clash", EA.s_clash), ("arrow", EA.s_whoosh),
                                                       ("shot", EA.s_shot), ("splash", EA.s_splash))}
    last = {}
    for ev in log.get("events", []):
        t, k = ev[0], ev[1]
        if t < 0 or t >= dur:
            continue
        if k == "order":
            typ, kind, team = ev[2], ev[3], ev[4]
            if typ == "charge" and str(kind).startswith("elephant"):
                for d in (0.0, 1.4):
                    sfx.add(EA.s_elephant(), t + d + rng.uniform(0, 0.3), 0.9, rng.uniform(-0.5, 0.5))
            if typ in ("charge", "move") and team == "A" and kind not in ("flag",) and t - last.get("horn", -99) > 8:
                sfx.add(EA.s_horn(), t, 0.6, -0.2); last["horn"] = t
            continue
        if len(ev) < 4:
            continue
        x, z = ev[2], ev[3]
        near = float(np.clip(1.2 - z / 60.0, 0.3, 1.0))
        gap = {"arrow": 0.03, "shot": 0.05, "splash": 0.15, "cannon": 0.2, "impact": 0.1}.get(k, 0.05)
        if t - last.get(k, -99) < gap:
            continue
        last[k] = t
        p = pan_of(t, x)
        if k == "arrow":
            sfx.add(bank["arrow"][int(rng.integers(6))], t, 0.35 * near, p)
        elif k == "shot":
            sfx.add(bank["shot"][int(rng.integers(6))], t, 0.55 * near, p)
        elif k == "cannon":
            sfx.add(EA.s_cannon(), t, 0.9, p)
        elif k == "splash":
            sfx.add(bank["splash"][int(rng.integers(6))], t, (0.3 if v3 else 0.5) * near, p)
        elif k == "impact":
            sfx.add(EA.s_thud(), t, 0.6 * near, p)
    if not fr:
        return sfx.x, bed.x, music.x
    melee = EA.bed_from(fr, 2, n, 0.3)
    t = 0.0
    while t < dur:
        m = float(melee[min(n - 1, int(t * SR))])
        rate = min(14.0, m / 12.0)
        if rate > 0.2:
            sfx.add(bank["clash"][int(rng.integers(6))], t, 0.30 * min(1.0, 0.4 + m / 300), rng.uniform(-0.8, 0.8))
            if rng.random() < 0.5:
                sfx.add(EA.s_thud(), t + 0.03, 0.25, rng.uniform(-0.8, 0.8))
            t += rng.exponential(1.0 / rate)
        else:
            t += 0.1
    cav = EA.bed_from(fr, 3, n, 0.5)
    t = 0.0
    while t < dur:
        c = float(cav[min(n - 1, int(t * SR))])
        if c > 0.5:
            sfx.add(EA.s_gallop(), t, 0.35 * min(1.0, c / 15), rng.uniform(-0.6, 0.6))
        t += 0.38 + rng.uniform(-0.05, 0.05)
    march = EA.bed_from(fr, 1, n, 0.6)
    melee_bed = EA.bed_from(fr, 2, n, 0.8)
    fire = EA.bed_from(fr, 6, n, 1.0)
    tt = np.arange(n) / SR
    roar = EA.bp(EA.noise(n), 220, 1600) * (np.clip(melee_bed / 250, 0, 1.0) * 0.5) * (1 + 0.3 * np.sin(2 * np.pi * 0.37 * tt))
    steps = EA.lp(EA.noise(n), 160) * np.clip(march / 200, 0, 1) * 1.8 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 1.9 * tt)))
    crackle = np.zeros(n)
    idx = rng.integers(0, n, max(1, int(dur * 220)))
    crackle[idx] = rng.uniform(-1, 1, len(idx))
    crackle = (EA.lp(EA.hp(crackle, 1500), 7000) * 1.5 + EA.lp(EA.noise(n), 500) * 0.6) * np.clip(fire / 40, 0, 1.0)
    if v3:
        crackle *= .3
    amb = roar + steps + crackle
    bed.x[:, 0] += amb.astype(np.float32); bed.x[:, 1] += np.roll(amb, 311).astype(np.float32)
    starts = [e[0] for e in log.get("events", []) if e[1] == "order" and len(e) > 2 and e[2] in ("move", "charge", "advance")]
    t0 = max(0.0, min(starts)) if starts else dur * 0.2
    inten = np.clip(EA.bed_from(fr, 2, n, 2.0) / 200 + EA.bed_from(fr, 1, n, 2.0) / 400, 0.15, 1.0)
    water = str(log.get("preset", "")).startswith(WATER)
    if v3 and water:
        inten = np.maximum(inten, np.clip(.22 + EA.bed_from(fr, 5, n, .6) / 55 + fire / 250, .22, .92))
    beat = 60 / 96
    pattern = [1.0, 0.0, 0.6, 0.0, 1.0, 0.4, 0.6, 0.4]
    t, i = t0, 0
    while t < dur - 1.0:
        a = pattern[i % 8] * float(inten[min(n - 1, int(t * SR))])
        if a > 0:
            music.add(EA.s_drum(1.0 + 0.4 * (i % 8 == 0)), t, 0.55 * a, -0.15 if i % 2 else 0.15)
        t += beat / 2; i += 1
    return sfx.x, bed.x, music.x


# ======================================================================= giọng
def load_voice(path, target_db=-20.0, reverb=0.0):
    """đọc WAV giọng, đưa về SR, chuẩn RMS (phần có tiếng) về target_db; reverb thêm đuôi 0,6 s.
    Trả về (tín hiệu float32, số mẫu lời gốc trước đuôi vang)."""
    y, sr = sf.read(path, dtype="float64", always_2d=False)
    if y.ndim > 1:
        y = y.mean(1)
    if sr != SR:
        y = resample_poly(y, SR, sr)
    y = norm_to(y, target_db, gate=-50)
    core = len(y)
    if reverb > 0:
        out = np.concatenate([y, np.zeros(int(0.6 * SR))])
        for d, a in ((0.043, 0.5), (0.089, 0.35), (0.147, 0.25), (0.231, 0.15), (0.337, 0.08)):
            k = int(d * SR); out[k:k + len(y)] += a * reverb * EA.lp(y, 3500)
        y = out
    return y.astype(np.float32), core


def speech_gate(x, n):
    """đường bao 0..1 cho biết lúc nào có lời (để hạ nền)."""
    v = np.abs(x[:, 0]) + np.abs(x[:, 1])
    ve = EA.movavg(v, int(0.05 * SR))
    gate = (ve > 0.01).astype(float)
    return np.clip(EA.movavg(gate, int(0.45 * SR)) * 1.6, 0, 1)


# ======================================================================= trộn một đoạn
def mix_segment(seg, timed_cues, cue_wavs, spec, out_wav, out_voice, event_log=None, seed=1, first=False, last=False):
    """trộn một đoạn: giọng MC + vai + tiếng hô, SFX trận (nếu có nhật ký), nền, nhạc; hạ nền khi có lời.
    Ghi out_wav (stereo float, dài đoạn + XF giây đuôi) và out_voice (mono 16 kHz, chỉ giọng, dài đúng đoạn).
    Nền vào mềm XF giây ở đầu đoạn (hòa với đuôi đoạn trước); đuôi XF giây sau mốc cuối là phần nền tắt dần
    sẽ cộng chồng lên đầu đoạn sau. Đoạn cuối phim: nền tắt dần 1,5 s trước mốc cuối, không đuôi.
    timed_cues: [{"vid", "role", "seg_start_s", "pan"?}]; cue_wavs: {vid: path}."""
    dur = seg["dur_ms"] / 1000.0
    n = int(round(dur * SR))
    nt = n + int(XF * SR)
    voice, shout, dialog = EA.Bus(nt), EA.Bus(nt), EA.Bus(nt)
    placed = []
    for c in timed_cues:
        p = cue_wavs.get(c["vid"])
        if not p or not os.path.exists(p):
            raise FileNotFoundError(f"thiếu WAV giọng cho cue {c['vid']}: {p}")
        role = c.get("role", "narrator")
        if role == "narrator":
            y, core = load_voice(p, -20.0); bus = voice; pan = 0.0
        elif role == "crowd":
            y, core = load_voice(p, -21.0, reverb=0.35); bus = shout; pan = float(c.get("pan", 0.0))
        else:
            y, core = load_voice(p, -20.5, reverb=0.06); bus = dialog; pan = float(c.get("pan", 0.0))
        t = float(c["seg_start_s"])
        if t < 0 or t * SR + core > n + 1:   # lịch cue đã kiểm (không cắt lời); đây là chốt an toàn
            raise ValueError(f"cue {c['vid']} ngoài đoạn {seg['seg_id']}: {t:.2f}–{t + core / SR:.2f}s, đoạn {dur:.2f}s")
        bus.add(y, t, 1.0, pan)
        placed.append(c["vid"])
    sfx = bed = drums = np.zeros((nt, 2), np.float32)
    if event_log:
        sfx, bed, drums = battle_layers(event_log, nt, seed)
    amb = ambience_layers(spec, nt, seed + 1)
    mus = music_layers(spec, nt, seed + 2)
    speech = voice.x + dialog.x + shout.x
    gate = speech_gate(speech, nt)
    duck = db(-14.0 * gate)
    duck_amb = db(-10.0 * gate)
    dgate = speech_gate(dialog.x + shout.x, nt) if spec.get("music_duck_dialog") else 0.0
    mduck = duck * db(-16.0 * dgate) if spec.get("music_duck_dialog") else duck
    duck_sh = db(-4.0 * speech_gate(voice.x + dialog.x, nt))
    beds = sfx * 0.8 * duck[:, None] + bed * 0.35 * duck[:, None] + amb * duck_amb[:, None] + \
        (mus * mduck[:, None] + drums * 0.6 * duck[:, None])
    # nền vào/ra mềm ở hai đầu đoạn (giọng không bị ảnh hưởng); đuôi XF dùng để hòa sang đoạn sau
    env = np.ones(nt, np.float32)
    k = int(XF * SR)
    if k:
        env[:k] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
        if last:
            kl = min(n, int(1.5 * SR))
            env[n - kl:n] = np.cos(np.linspace(0, np.pi / 2, kl)) ** 2
            env[n:] = 0.0
        else:
            env[n:n + k] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    mix = (voice.x + dialog.x) * 1.25 + shout.x * duck_sh[:, None] * 0.9 + beds * env[:, None]
    sos = butter(4, 15000, "low", fs=SR, output="sos")
    mix = np.stack([sosfiltfilt(sos, mix[:, c]) for c in (0, 1)], 1).astype(np.float32)
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    sf.write(out_wav, mix, SR, subtype="FLOAT")
    vq = (speech[:n, 0] + speech[:n, 1]) * 0.5
    sf.write(out_voice, resample_poly(vq, QA_SR, SR).astype(np.float32), QA_SR, subtype="FLOAT")
    return {"samples": n, "tail": nt - n, "cues": placed, "peak": float(np.abs(mix).max()),
            "speech_rms_db": rms_db(speech[:n, 0]), "beds_rms_db": rms_db(beds[:n, 0], gate=-90)}


# ======================================================================= ghép cả phim
def assemble(seg_wavs, seg_voice, out_wav, out_voice, fade_tail=0.05):
    """nối các WAV đoạn theo thứ tự: phần đuôi XF của đoạn trước cộng chồng vào đầu đoạn sau (hòa nền).
    Ghi tuần tự, không nạp cả phim vào RAM. Trả về tổng số mẫu."""
    carry = None
    total = 0
    with sf.SoundFile(out_wav, "w", SR, 2, subtype="FLOAT") as fo:
        for i, (p, body) in enumerate(seg_wavs):
            y, sr = sf.read(p, dtype="float32", always_2d=True)
            assert sr == SR
            yb, yt = y[:body], y[body:]
            if carry is not None:
                m = min(len(carry), len(yb))
                yb[:m] += carry[:m]
            last = i == len(seg_wavs) - 1
            if last and fade_tail:
                k = min(len(yb), int(fade_tail * SR))
                yb[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
            fo.write(yb)
            total += len(yb)
            carry = yt if len(yt) else None
    with sf.SoundFile(out_voice, "w", QA_SR, 1, subtype="FLOAT") as fv:
        for p in seg_voice:
            v, _ = sf.read(p, dtype="float32")
            fv.write(v)
    return total


# ======================================================================= master + đo
def ff(args, **kw):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin"] + args, capture_output=True, text=True, **kw)


def loudnorm_measure(path, extra_af=""):
    r = ff(["-i", path, "-vn", "-af", extra_af + "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"])
    s = r.stderr
    if "{" not in s:
        raise RuntimeError(f"không đo được loudness {path}: {s[-800:]}")
    return json.loads(s[s.rindex("{"):s.rindex("}") + 1])


def ebur128(path):
    """đo bằng bộ ebur128 (true peak): {'I': LUFS, 'LRA': LU, 'TP': dBTP}."""
    r = ff(["-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = r.stderr
    i = s.rfind("Summary:")
    tail = s[i:] if i >= 0 else s
    g = lambda pat: (lambda m: float(m.group(1)) if m else None)(re.search(pat, tail))
    return {"I": g(r"I:\s+(-?[\d.]+|-inf)\s+LUFS"), "LRA": g(r"LRA:\s+(-?[\d.]+)\s+LU"),
            "TP": g(r"Peak:\s+(-?[\d.]+|-inf)\s+dBFS")}


def master(premix, workdir, target_i=-14.0, tp_max=-1.5, log=print):
    """loudnorm hai lượt (như engine/audio.cmd_mix) rồi mã hóa AAC 256k; chỉnh gain tới khi đỉnh thật trên AAC
    ≤ tp_max. Trả về (đường dẫn .m4a, thông số đo trên AAC)."""
    js = loudnorm_measure(premix, PRE_CHAIN)
    af = PRE_CHAIN + (f"loudnorm=I={target_i}:TP=-2:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
                      f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
                      ",alimiter=limit=0.7:attack=1:release=40:level=false")
    mwav = os.path.join(workdir, "master.wav")
    r = ff(["-y", "-loglevel", "error", "-i", premix, "-af", af, "-ar", str(SR), "-c:a", "pcm_f32le", mwav])
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    m4a = os.path.join(workdir, "audio.m4a")
    tries = []

    def enc(gain):
        r = ff(["-y", "-loglevel", "error", "-i", mwav, "-af", f"volume={gain:.3f}dB", "-c:a", "aac", "-b:a", "256k",
                "-ar", str(SR), "-ac", "2", "-metadata", f"comment={AI_LABEL}", m4a])
        if r.returncode:
            raise RuntimeError(r.stderr[-1500:])
        j = loudnorm_measure(m4a)
        res = {"gain_db": round(gain, 3), "I": float(j["input_i"]), "TP": float(j["input_tp"]), "LRA": float(j["input_lra"])}
        tries.append(res)
        log(f"  vòng chỉnh đỉnh: gain {gain:+.2f} dB -> {res['I']} LUFS, {res['TP']} dBTP")
        return res
    gain, lo, hi = 0.0, None, 0.6
    res = enc(gain)
    for _ in range(7):
        ok_tp = res["TP"] <= tp_max
        if ok_tp:
            lo = gain
            if res["TP"] > tp_max - 0.7 or abs(res["I"] - target_i) <= 0.3 or hi - gain < 0.1:
                break
            gain = (gain + hi) / 2
        else:
            hi = gain
            gain = (lo + gain) / 2 if lo is not None else gain - (res["TP"] - tp_max + 0.15)
        res = enc(gain)
    if res["TP"] > tp_max and lo is not None:
        res = enc(lo)
    os.remove(mwav)
    return m4a, {"first_pass": {k: js[k] for k in ("input_i", "input_tp", "input_lra")}, "tries": tries, "final": res}
