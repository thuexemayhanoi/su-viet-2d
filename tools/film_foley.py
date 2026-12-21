# -*- coding: utf-8 -*-
"""Tiếng động (foley) và nền bổ sung cho bộ trộn phim – tổng hợp thủ tục bằng numpy/scipy, chạy CPU.

Không dùng mẫu âm thanh tải về: mọi tiếng là mô hình đơn giản (cộng hưởng mode, nhiễu lọc, chuỗi xung
"dính–trượt", cộng sóng hài). Mỗi lớp lấy bộ sinh số ngẫu nhiên riêng từ (seed, tên lớp) nên cùng seed thì
ra cùng mẫu, và thêm/bớt một lớp không làm đổi các lớp khác (checkpoint trộn ổn định).

tools/film_audio.py đọc hướng âm thanh (audio_direction) thành spec["foley"] rồi gọi render_foley();
ở đây chỉ có tổng hợp + xếp lịch. Mức đỉnh ghi theo dBFS trước khi hạ nền dưới lời (film_audio làm):
SFX −14 dB, nền −10 dB, nhạc theo luật nhạc.

Mã âm (docs/production/ASSET_GAP.md):
  SFX:bat      bát/chén gốm chạm, đặt; bát gỗ; đồng chạm; rót nước
  SFX:but      bút lông trên giấy; giấy sột soạt; lật trang; gấp giấy
  SFX:chieng   chiêng/cồng; chuông chùa; chuông nhỏ
  SFX:trong_le trống lễ (da) và trống đồng (mặt đồng) – khác trống trận
  SFX:chim     chim ban ngày, bình minh (dày), chim nước (cò/vạc/bói cá/gà nước), chim xa, cu gáy
  SFX:hoi_tho  hơi thở không thanh (hít/thở ra, thở dài, thở gấp) – chỉ đặt vào khoảng lặng lời, không có giọng
  SFX:tre      tre kẽo kẹt (đòn gánh), gõ tre, đan nan/giỏ, nhạc tre (gõ ống tre theo ngũ cung)
  SFX:vai      vải/áo sột soạt; cờ/buồm bay phần phật
  SFX:go       gỗ chạm/gõ, kẽo kẹt, cửa gỗ, chà/quét, mõ
  SFX:buoc     bước chân (đất, gỗ/guốc, sỏi, lá) – không dùng trong trận có nhật ký
  SFX:mai_cheo nhịp mái chèo (khua nước, xoáy, cọc chèo, giọt)
  AMB:con_trung dế/côn trùng đêm, ếch nhái
  AMB:mua      mưa (nhỏ/vừa/to), giọt nước, sấm xa
  AMB:la       lá xào xạc theo cơn gió, lá khô, lau sậy, lá tre, cỏ
  MUS:dan_day  đàn dây gảy (dây trầm, đàn tranh, đàn bầu) – thuộc nhạc, tắt khi "không nhạc"
  MUS:sao_chu_de motif sáo chủ đề cố định của series – thuộc nhạc
"""
import zlib
from functools import lru_cache

import numpy as np
from scipy.signal import butter, lfilter, sosfilt

SR = 48000
_NYQ_SAFE = 0.45 * SR
FOLEY_VERSION = "film_foley/1"
CTRL = 100                     # tần số đường điều khiển (Hz) cho lịch & đường bao
HF_LP = 8000.0                 # chặn trên chung (bậc 4) cho foley/nền mới: không có hiss > 10 kHz


# ======================================================================= tiện ích
def layer_rng(seed, name):
    """bộ sinh riêng cho một lớp: phụ thuộc (seed, tên) – không phụ thuộc thứ tự gọi các lớp khác."""
    return np.random.default_rng([int(seed) % (2 ** 32), zlib.crc32(name.encode("utf-8"))])


@lru_cache(maxsize=1024)
def _sos(kind, a, b=None, order=2):
    if kind == "band":
        return butter(order, [a, b], "band", fs=SR, output="sos")
    return butter(order, a, kind, fs=SR, output="sos")


def bp(x, lo, hi, order=2):
    hi = min(float(hi), _NYQ_SAFE)
    lo = max(15.0, min(float(lo), hi * 0.92))
    return sosfilt(_sos("band", round(lo, 1), round(hi, 1), order), x)


def lp(x, f, order=2):
    return sosfilt(_sos("low", round(min(float(f), _NYQ_SAFE), 1), None, order), x)


def hp(x, f, order=2):
    return sosfilt(_sos("high", round(float(f), 1), None, order), x)


def _n(dur):
    return max(1, int(round(dur * SR)))


def _t(m):
    return np.arange(m) / SR


def env_ad(m, a, d):
    t = _t(m)
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def env_ar(m, a, r):
    """lên cos trong a giây, giữ, xuống cos trong r giây."""
    e = np.ones(m)
    ka, kr = min(m, _n(a)), min(m, _n(r))
    if ka > 1:
        e[:ka] = np.sin(np.linspace(0, np.pi / 2, ka)) ** 2
    if kr > 1:
        e[m - kr:] *= np.cos(np.linspace(0, np.pi / 2, kr)) ** 2
    return e


def peak1(x):
    p = float(np.max(np.abs(x))) if x.size else 0.0
    return x / p if p > 0 else x


def fades(x, a=0.002, r=0.008):
    m = len(x)
    ka, kr = min(m, _n(a)), min(m, _n(r))
    if ka > 1:
        x[:ka] *= np.linspace(0, 1, ka)
    if kr > 1:
        x[m - kr:] *= np.linspace(1, 0, kr)
    return x


def db(x):
    return 10 ** (x / 20.0)


def resonators(x, specs):
    """dãy bộ cộng hưởng hai cực [(tần số, băng thông, khuếch đại)], cộng lại."""
    y = np.zeros(len(x))
    for f, bw, g in specs:
        if f >= _NYQ_SAFE:
            continue
        r = np.exp(-np.pi * bw / SR)
        a = [1.0, -2 * r * np.cos(2 * np.pi * f / SR), r * r]
        y += g * lfilter([1 - r], a, x)
    return y


def modal(rng, f0, ratios, amps, decays, dur, jitter=0.006, beat=0.0):
    """tổng các mode tắt dần (chuông, gốm, gỗ, đồng); beat>0 thêm mode lệch nhẹ tạo phách."""
    m = _n(dur)
    t = _t(m)
    x = np.zeros(m)
    for r, a, d in zip(ratios, amps, decays):
        f = f0 * r * (1 + rng.uniform(-jitter, jitter))
        if f >= 0.42 * SR:
            continue
        x += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi)) * np.exp(-t / d)
        if beat > 0:
            x += 0.45 * a * np.sin(2 * np.pi * (f + beat * rng.uniform(0.6, 1.4)) * t + rng.uniform(0, 2 * np.pi)) \
                * np.exp(-t / (d * 0.9))
    return x


def mix_at(x, y, at=0):
    """cộng y vào x từ mẫu at (cắt phần thừa); trả x."""
    at = int(at)
    k = max(0, min(len(y), len(x) - at))
    if k:
        x[at:at + k] += y[:k]
    return x


def click(rng, dur=0.004, lo=1800, hi=7000):
    m = _n(dur)
    return bp(rng.standard_normal(m), lo, hi) * env_ad(m, 0.0003, dur / 4)


def distant(x, amount):
    """xa dần: lọc thấp + vài phản xạ sớm; amount 0..1. Trả mảng dài hơn 60 ms."""
    if amount <= 0:
        return x
    y = lp(np.concatenate([x, np.zeros(_n(0.06))]), 7500 * (1 - 0.6 * amount))
    out = y.copy()
    for d, g in ((0.013, 0.30), (0.029, 0.22), (0.047, 0.15)):
        k = _n(d)
        out[k:] += g * amount * y[:len(y) - k]
    return out


def place(bus, sig, t, gain_db=0.0, pan=0.0):
    """cộng tín hiệu mono vào bus stereo (n, 2) tại t giây, pan công suất bằng nhau."""
    i = int(round(t * SR))
    n = len(bus)
    if i >= n or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]
        i = 0
    sig = sig[: n - i]
    g = db(gain_db)
    pan = float(np.clip(pan, -1, 1))
    bus[i:i + len(sig), 0] += (sig * g * np.cos((pan + 1) * np.pi / 4)).astype(np.float32)
    bus[i:i + len(sig), 1] += (sig * g * np.sin((pan + 1) * np.pi / 4)).astype(np.float32)


def ctrl_curve(rng, n, rate_hz=0.25, lo=0.0, hi=1.0):
    """đường điều khiển trơn ngẫu nhiên (cơn gió, mức hoạt động) dài n mẫu."""
    k = max(4, int(n / SR * CTRL) + 2)
    w = max(1, int(CTRL / max(rate_hz, 1e-3)))
    v = rng.standard_normal(k + 2 * w)
    c = np.convolve(v, np.hanning(2 * w + 1), "same")[w:w + k]
    c = (c - c.min()) / (np.ptp(c) + 1e-9)
    xs = np.arange(k) / CTRL
    return np.interp(np.arange(n) / SR, xs, lo + (hi - lo) * c)


def rms_db(x):
    x = np.asarray(x, np.float64)
    return float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)) if x.size else -120.0


# ======================================================================= SFX:bat – gốm, gỗ, đồng, rót
def s_bat(rng, kind="cham"):
    if kind == "rot":
        return s_rot(rng)
    if kind == "go":                                   # bát/chén gỗ: "tốc" ngắn, ấm
        x = modal(rng, rng.uniform(320, 620), (1, 2.6, 4.9, 7.3), (1, .5, .25, .1), (.09, .05, .03, .02), .35)
        mix_at(x, 0.5 * click(rng, .005, 800, 4000))
        x += 0.4 * lp(rng.standard_normal(len(x)), 500) * env_ad(len(x), .001, .02)
    elif kind == "dong":                               # đồng chạm: ngân, có phách
        x = modal(rng, rng.uniform(650, 1100), (1, 2.76, 5.40, 8.93), (1, .6, .35, .18), (1.6, 1.0, .6, .35),
                  2.2, beat=rng.uniform(.8, 2.5))
        mix_at(x, 0.35 * click(rng, .003, 2500, 7500))
    elif kind == "dat":                                # đặt bát xuống mặt gỗ: thịch + gốm tắt nhanh + cọ
        m = _n(.45)
        x = lp(rng.standard_normal(m), 450) * env_ad(m, .001, .025) * 1.4
        x += 0.5 * modal(rng, rng.uniform(950, 1500), (1, 2.71, 5.15), (1, .5, .2), (.12, .06, .03), .45)
        sc = _n(.06)
        x[:sc] += 0.25 * bp(rng.standard_normal(sc), 900, 4000) * env_ar(sc, .01, .03)
    else:                                              # chạm nhẹ gốm/sành: tiếng "cạch" trong, ngân ngắn
        f0 = rng.uniform(950, 1700)
        x = modal(rng, f0, (1, 2.71, 5.15), (1, .55, .25), (.55, .25, .11), .9, beat=rng.uniform(0, 3))
        mix_at(x, 0.6 * click(rng, .003, 2000, 7000))
        if rng.random() < 0.35:                        # nảy nhẹ
            k = _n(rng.uniform(.06, .15))
            y = 0.35 * modal(rng, f0, (1, 2.71, 5.15), (1, .55, .25), (.35, .15, .07), .9 - k / SR)
            x[k:] += y[:len(x) - k]
    return peak1(fades(lp(x, 8000)))


def s_rot(rng):
    """rót nước vào bát: dòng chảy + bọt khí cao dần khi đầy."""
    dur = rng.uniform(1.4, 2.6)
    m = _n(dur)
    x = 0.22 * bp(rng.standard_normal(m), 250, 2500) * (0.7 + 0.3 * ctrl_curve(rng, m, 3.0))
    for _ in range(int(dur * rng.uniform(40, 70))):
        t0 = rng.uniform(0.05, dur - 0.05)
        f = rng.uniform(450, 700) * (1 + 1.3 * t0 / dur) * rng.uniform(0.85, 1.15)
        L = _n(rng.uniform(0.006, 0.016))
        tt = _t(L)
        k = 0.35 / (L / SR)
        b = np.sin(2 * np.pi * f * (tt + 0.5 * k * tt ** 2)) * np.exp(-tt / (L / SR / 3)) * rng.uniform(.3, 1)
        a = int(t0 * SR)
        x[a:a + L] += b[:max(0, min(L, m - a))]
    return peak1(fades(lp(x * env_ar(m, .08, .25), 7000)))


# ======================================================================= SFX:but – bút lông, giấy
def _brush_stroke(rng, dur):
    m = _n(dur)
    tex = np.abs(lp(rng.standard_normal(m), 40))
    tex = 0.6 + 0.4 * tex / (tex.mean() + 1e-9)
    hi = bp(rng.standard_normal(m), 1400, 5200) * tex
    lo = 0.25 * bp(rng.standard_normal(m), 400, 1200)
    return (hi + lo) * env_ar(m, rng.uniform(.02, .05), rng.uniform(.05, .1))


def _crinkle(rng, dur, rate=250, lo=1200, hi=6500, bed=0.25):
    m = _n(dur)
    imp = np.zeros(m)
    k = max(1, int(dur * rate))
    idx = rng.integers(0, m, k)
    imp[idx] = rng.lognormal(0, 0.8, k) * rng.choice([-1, 1], k)
    burst = np.zeros(m)
    for _ in range(int(rng.integers(2, 5))):
        c, w = rng.uniform(0.1, 0.9) * dur, rng.uniform(0.05, 0.2)
        burst += np.exp(-0.5 * ((_t(m) - c) / w) ** 2)
    x = bp(imp, lo, hi) * burst + bed * bp(rng.standard_normal(m), 700, 4000) * burst
    return x * env_ar(m, .01, .05)


def s_but(rng, kind="viet"):
    if kind == "giay":
        x = _crinkle(rng, rng.uniform(.4, 1.1))
    elif kind == "lat":                                 # lật trang: tiếng "xoạt" quét tần + sột đầu + phạch cuối
        dur = rng.uniform(.5, .85)
        m = _n(dur)
        x = np.zeros(m)
        nch = 10
        w = m // nch * 2
        win = np.hanning(w)
        for i in range(nch - 1):
            a = i * (m // nch)
            fc = 900 + (3500 - 900) * i / (nch - 2)
            seg = bp(rng.standard_normal(w), fc * 0.6, fc * 1.6) * win
            x[a:a + w] += seg[:max(0, min(w, m - a))]
        x *= np.sin(np.pi * np.linspace(0, 1, m)) ** 1.5
        cr = _crinkle(rng, .14, 350)
        x[:len(cr)] += 0.8 * cr
        f = _n(.08)
        a = int(rng.uniform(.7, .88) * m)
        flap = bp(rng.standard_normal(f), 150, 700) * env_ad(f, .001, .025)
        x[a:a + f] += 1.2 * flap[:max(0, min(f, m - a))]
    elif kind == "gap":                                 # gấp giấy: sột + miết nếp + sột
        a = _crinkle(rng, .3, 300)
        r = _n(.15)
        rasp = bp(rng.standard_normal(r), 1500, 5000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 60 * _t(r)))) \
            * env_ar(r, .01, .04)
        x = np.concatenate([a, np.zeros(_n(.05)), 0.8 * rasp, np.zeros(_n(.08)), 0.7 * _crinkle(rng, .25, 250)])
    else:                                               # viết bút lông: một nhóm nét
        parts = []
        for _ in range(int(rng.integers(3, 8))):
            parts.append(_brush_stroke(rng, rng.uniform(.12, .45)) * rng.uniform(.6, 1.0))
            parts.append(np.zeros(_n(rng.uniform(.08, .35))))
        x = np.concatenate(parts)
    return peak1(fades(lp(x, 8000)))


# ======================================================================= SFX:chieng / SFX:trong_le
def s_chieng(rng, kind="chieng"):
    if kind == "chuong":                                # chuông chùa lớn, đánh bằng chày gỗ
        f0 = rng.uniform(110, 180)
        x = modal(rng, f0, (0.5, 1, 1.19, 1.5, 2, 2.5, 2.66, 3, 4), (.7, 1, .6, .35, .55, .2, .15, .12, .08),
                  (9, 6, 4.5, 3, 2.5, 1.8, 1.5, 1.2, 0.9), 10.0, jitter=.003, beat=rng.uniform(.3, .9))
        m = _n(.12)
        x[:m] += 0.6 * lp(rng.standard_normal(m), 400) * env_ad(m, .002, .04)
    elif kind == "chuong_nho":                          # chuông nhỏ/chuông tay
        x = modal(rng, rng.uniform(900, 1500), (1, 2.0, 2.6, 3.0, 4.2), (1, .5, .35, .25, .12),
                  (2.2, 1.6, 1.0, .8, .5), 3.2, jitter=.003, beat=rng.uniform(1, 3))
        mix_at(x, 0.25 * click(rng, .003, 2500, 7000))
    else:                                               # chiêng/cồng có núm: cao độ rõ, ngân dài, phách
        x = modal(rng, rng.uniform(180, 300), (1, 2.0, 2.98, 3.96, 5.12, 6.7), (1, .5, .35, .2, .12, .08),
                  (4.0, 2.6, 2.0, 1.4, 1.0, .7), 6.5, jitter=.008, beat=rng.uniform(.4, 1.5))
        m = _n(.05)
        x[:m] += 0.5 * lp(rng.standard_normal(m), 900) * env_ad(m, .001, .012)
    return peak1(fades(lp(x, 7000), .001, .3))


def s_trong_dong(rng):
    """trống đồng: thịch trầm + các mode mặt đồng tròn (tỉ lệ đĩa tròn)."""
    dur = 3.0
    m = _n(dur)
    t = _t(m)
    f = rng.uniform(90, 130) * (1 + 0.25 * np.exp(-t * 25))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(m, .002, .25)
    x += 0.55 * modal(rng, rng.uniform(250, 400), (1, 2.09, 3.43, 3.91, 5.98, 6.15, 8.6),
                      (1, .7, .5, .45, .3, .25, .12), (1.2, .9, .7, .6, .4, .4, .25), dur, beat=rng.uniform(.5, 2))
    x[:_n(.02)] += 0.4 * lp(rng.standard_normal(_n(.02)), 1500) * env_ad(_n(.02), .0005, .005)
    return peak1(fades(lp(x, 7000), .001, .2))


def s_trong_da(rng, big=1.0):
    """trống da (trống lễ/trống mộc): thân gỗ trầm, mặt da căng – bộ sinh riêng, không dùng rng chung của engine."""
    m = _n(1.1)
    t = _t(m)
    f = 58 * big ** -0.3 + 45 * np.exp(-t * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(m, .002, .32 * big ** .5)
    skin = 0.5 * bp(rng.standard_normal(m), 120, 900) * env_ad(m, .001, .05)
    return peak1(fades(body + skin, .0005, .05))


def drum_track(rng, n, kind="tran", gain_db=0.0, rate=1.0, count=None, big=1.2):
    """lớp trống theo hướng âm thanh. tran: nhịp 2 s, phách mạnh mỗi 4 (như bản cũ);
    le: trống lễ chậm (nhóm 3 tiếng, nghỉ); dong: trống đồng thưa. count giới hạn số tiếng (một nhịp, hai tiếng…)."""
    bus = np.zeros((n, 2), np.float32)
    dur = n / SR
    hits = []
    if kind == "le":
        t, i = 1.5, 0
        step = 2.4 / max(rate, 0.25)
        while t < dur - 2.0:
            if i % 4 != 3:
                hits.append((t, -2.0 if i % 4 == 0 else -7.0, 0.08 * (-1) ** i, 1.45))
            t += step / 2 if i % 4 < 2 else step
            i += 1
    elif kind == "dong":
        t = 2.0
        while t < dur - 3.0:
            hits.append((t, -1.0, rng.uniform(-.2, .2), 0.0))
            if rng.random() < 0.4:
                hits.append((t + rng.uniform(.5, .8), -6.0, rng.uniform(-.2, .2), 0.0))
            t += rng.uniform(4.0, 6.5) / max(rate, 0.25)
    else:
        t, i = 2.0, 0
        while t < dur - 1.5:
            hits.append((t, -1.0 if i % 4 == 0 else -7.0, -0.1 if i % 2 else 0.1, big))
            t += 2.0 / max(rate, 0.25)
            i += 1
    if count is not None:
        hits = hits[:max(0, int(count))]
    base = -15.0 if kind == "tran" else -19.0
    for t, g, p, b in hits:
        sig = s_trong_dong(rng) if kind == "dong" else s_trong_da(rng, b)
        place(bus, sig, t, base + g + gain_db, p)
    return bus


# ======================================================================= SFX:chim – chim, theo cá thể
def _bird_call(rng, ind):
    typ, f, sp = ind["type"], ind["f"], ind["speed"]
    v = lambda a=0.06: 1 + rng.uniform(-a, a)
    if typ == "chirp":                                   # chíp: quét tần ngắn, 1–4 tiếng
        parts = []
        for _ in range(int(rng.integers(1, 5))):
            L = _n(rng.uniform(.04, .11) / sp)
            tt = _t(L)
            f1 = f * v()
            sweep = ind["sweep"] * f1
            ph = 2 * np.pi * (f1 * tt + 0.5 * sweep / (L / SR) * tt ** 2)
            c = (np.sin(ph) + 0.15 * np.sin(2 * ph)) * np.sin(np.pi * tt / tt[-1]) ** 2
            parts += [c, np.zeros(_n(rng.uniform(.05, .12) / sp))]
        x = np.concatenate(parts)
    elif typ == "trill":                                 # lảnh lót: chuỗi xung nhanh
        k = int(rng.integers(8, 20))
        pr = ind["prate"] * v(.08)
        L = _n(1 / pr)
        tt = _t(L)
        x = np.concatenate([np.sin(2 * np.pi * f * v(.02) * (1 - 0.15 * tt / tt[-1]) * tt)
                            * np.sin(np.pi * tt / tt[-1]) ** 2 * (1 - 0.4 * j / k) for j in range(k)])
    elif typ == "whistle":                               # huýt: 2–3 nốt lượn, rung nhẹ
        parts = []
        for j in range(int(rng.integers(2, 4))):
            L = _n(rng.uniform(.15, .32) / sp)
            tt = _t(L)
            f1 = f * ind["notes"][j % len(ind["notes"])] * v(.02)
            fi = f1 * (1 + 0.06 * np.sin(np.pi * tt / tt[-1]) * ind["bend"]) * (1 + .006 * np.sin(2 * np.pi * 28 * tt))
            ph = 2 * np.pi * np.cumsum(fi) / SR
            parts += [(np.sin(ph) + .08 * np.sin(2 * ph)) * env_ar(L, .02, .05), np.zeros(_n(.04))]
        x = np.concatenate(parts)
    elif typ == "coo":                                   # cu gáy: 2–4 nốt trầm mềm
        parts = []
        for j in range(int(rng.integers(2, 5))):
            L = _n(rng.uniform(.25, .4))
            tt = _t(L)
            fi = f * (1.08 if j == 1 else 1.0) * (1 - 0.06 * tt / tt[-1])
            ph = 2 * np.pi * np.cumsum(fi) / SR
            parts += [(np.sin(ph) + .25 * np.sin(2 * ph)) * env_ar(L, .06, .12), np.zeros(_n(rng.uniform(.12, .25)))]
        x = lp(np.concatenate(parts), 2500)
    elif typ == "heron":                                 # cò/vạc: "quác" khàn
        L = _n(rng.uniform(.22, .4))
        tt = _t(L)
        fi = f * (1 - 0.15 * tt / tt[-1]) * (1 + .03 * rng.standard_normal(L).cumsum() / np.sqrt(L))
        ph = 2 * np.pi * np.cumsum(fi) / SR
        x = sum(np.sin(k * ph) / k ** .7 for k in range(1, 9) if k * f < 6000)
        x = bp(x * (1 + .5 * lp(rng.standard_normal(L), 80)), 350, 4000) * env_ar(L, .02, .08)
    elif typ == "kingfisher":                            # bói cá: "chíí" cao, lặp
        parts = []
        for _ in range(int(rng.integers(2, 5))):
            L = _n(rng.uniform(.08, .14))
            tt = _t(L)
            parts += [np.sin(2 * np.pi * f * v(.02) * (1 + .05 * tt / tt[-1]) * tt) * np.sin(np.pi * tt / tt[-1]),
                      np.zeros(_n(rng.uniform(.08, .15)))]
        x = np.concatenate(parts)
    else:                                                # gà nước: "cục cục" mũi
        parts = []
        for j in range(int(rng.integers(5, 10))):
            L = _n(.07)
            tt = _t(L)
            ph = 2 * np.pi * f * v(.03) * tt
            parts += [bp(sum(np.sin(k * ph) / k for k in range(1, 6)), 700, 3500) * env_ad(L, .004, .025),
                      np.zeros(_n(1 / ind["prate"]))]
        x = np.concatenate(parts)
    return fades(x)


def _bird(rng, typ, dist):
    f = {"chirp": rng.uniform(2600, 4800), "trill": rng.uniform(3000, 5200), "whistle": rng.uniform(1700, 3000),
         "coo": rng.uniform(420, 620), "heron": rng.uniform(380, 650), "kingfisher": rng.uniform(4300, 5600),
         "waterhen": rng.uniform(850, 1300)}[typ]
    base = [1.0, 1.122, 1.335, 1.498, 0.891]
    return {"type": typ, "f": f, "speed": rng.uniform(.8, 1.25), "sweep": rng.uniform(-.45, .35),
            "prate": rng.uniform(12, 24) if typ == "trill" else rng.uniform(3, 5),
            "notes": [base[int(i)] for i in rng.integers(0, 5, 3)], "bend": rng.uniform(-1, 1),
            "dist": dist, "pan": rng.uniform(-.8, .8),
            "every": {"heron": 26, "kingfisher": 15, "waterhen": 19, "coo": 11}.get(typ, 7.0)}


def birds_bed(rng, n, variants=("ngay",), gain_db=0.0, rate=1.0, water=False):
    """chim theo cá thể (mỗi con giữ cao độ/nhịp riêng). ngay: 3 con, thưa; sang: bình minh 5–6 con dày;
    song: cò/vạc, bói cá, gà nước + 1 chim nhỏ; xa: 2 con xa, thưa; cu: cu gáy."""
    v = set(variants)
    inds = []
    if "sang" in v:
        inds += [_bird(rng, t, rng.uniform(.1, .7)) for t in ("chirp", "trill", "whistle", "chirp", "trill")]
        inds.append(_bird(rng, "coo", .6))
        for b in inds:
            b["every"] *= 0.4
    if "ngay" in v or not v & {"sang", "song", "xa", "cu"}:
        inds += [_bird(rng, t, rng.uniform(.2, .8)) for t in ("chirp", "whistle", "trill")]
    if "song" in v:
        inds += [_bird(rng, t, rng.uniform(.35, .85)) for t in ("heron", "kingfisher", "waterhen")]
        if not v & {"ngay", "sang"}:
            inds.append(_bird(rng, "chirp", rng.uniform(.4, .9)))
    elif water and v & {"ngay", "sang"}:                 # cảnh sông/đầm nhưng không gọi chim nước: thêm 1 con
        inds.append(_bird(rng, ("heron", "kingfisher", "waterhen")[int(rng.integers(3))], rng.uniform(.5, .9)))
    if "xa" in v:
        inds += [_bird(rng, t, rng.uniform(.75, 1.0)) for t in ("chirp", "whistle")]
        for b in inds:
            b["every"] *= 1.6
            b["dist"] = max(b["dist"], .7)
    if "cu" in v:
        inds.append(_bird(rng, "coo", .5))
    bus = np.zeros((n, 2), np.float32)
    dur = n / SR
    for b in inds:
        t = rng.uniform(.5, b["every"])
        while t < dur - 1.5:
            c = _bird_call(rng, b)
            c = distant(c, b["dist"] * .9)
            place(bus, c, t, -29.0 - 11.0 * b["dist"] + gain_db + rng.uniform(-2, 1), b["pan"] + rng.uniform(-.05, .05))
            t += len(c) / SR + rng.exponential(b["every"] / max(rate, .2)) + .3
    return bus


# ======================================================================= SFX:hoi_tho – hơi thở không thanh
def s_tho(rng, kind="nhe"):
    """hít vào / thở ra bằng nhiễu lọc (không có thành phần hữu thanh, không formant lời nói)."""
    def breath(dur, lo, hi, a, r, tilt_from=None):
        m = _n(dur)
        x = bp(rng.standard_normal(m), lo, hi)
        x += 0.3 * resonators(rng.standard_normal(m) * 0.05, [(rng.uniform(900, 1300), 300, 1.0),
                                                               (rng.uniform(1800, 2500), 500, .6)])
        if tilt_from:                                  # thở dài: phổ trầm dần
            k = max(1, m // 6)
            y = np.zeros(m)
            w = np.hanning(2 * k)
            for i in range(0, m, k):
                fc = tilt_from * (1 - 0.6 * i / m)
                s = lp(x[i:i + 2 * k], fc) * w[:len(x[i:i + 2 * k])]
                y[i:i + len(s)] += s
            x = y
        return x * env_ar(m, a, r)
    if kind == "dai":
        x = np.concatenate([0.6 * breath(rng.uniform(.7, 1.0), 600, 2600, .35, .2), np.zeros(_n(.12)),
                            breath(rng.uniform(1.5, 2.1), 250, 1900, .08, 1.0, tilt_from=1900)])
    elif kind == "gap":
        parts = []
        for _ in range(int(rng.integers(4, 8))):
            parts += [0.7 * breath(rng.uniform(.25, .35), 600, 2600, .08, .08),
                      breath(rng.uniform(.3, .42), 300, 1800, .04, .15)]
        x = np.concatenate(parts)
    else:
        x = np.concatenate([0.6 * breath(rng.uniform(.6, 1.0), 600, 2600, .3, .25), np.zeros(_n(rng.uniform(.15, .3))),
                            breath(rng.uniform(.9, 1.4), 250, 1700, .1, .6)])
    return peak1(fades(lp(x, 5000), .01, .05))


# ======================================================================= SFX:tre – tre, nan, giỏ
def stick_slip(rng, dur, f_lo, f_hi, res, jitter=0.15):
    """kẽo kẹt: chuỗi xung dính–trượt (tần số lượn f_lo→f_hi→f_lo) kích dãy cộng hưởng."""
    m = _n(dur)
    tt = _t(m) / dur
    fr = f_lo + (f_hi - f_lo) * np.sin(np.pi * tt) ** rng.uniform(.6, 1.6)
    ph = np.cumsum(fr * (1 + jitter * lp(rng.standard_normal(m), 30))) / SR
    imp = np.zeros(m)
    edges = np.nonzero(np.diff(np.floor(ph)) > 0)[0]
    imp[edges] = rng.uniform(.5, 1.0, len(edges))
    y = hp(resonators(imp, res), 60)                   # bỏ DC của chuỗi xung một chiều
    return y * env_ar(m, dur * .2, dur * .3)


def s_tre(rng, kind="tre"):
    if kind == "tre":
        kind = "keo" if rng.random() < 0.5 else "go"
    if kind == "keo":                                   # tre/đòn gánh kẽo kẹt
        x = stick_slip(rng, rng.uniform(.35, .8), rng.uniform(60, 90), rng.uniform(150, 220),
                       [(rng.uniform(400, 520), 80, 1), (rng.uniform(1000, 1250), 150, .6), (rng.uniform(1800, 2100), 250, .3)])
        if rng.random() < .5:
            x = np.concatenate([x, np.zeros(_n(rng.uniform(.2, .4))),
                                0.7 * stick_slip(rng, rng.uniform(.3, .6), 70, 160,
                                                 [(460, 80, 1), (1100, 150, .6), (1950, 250, .3)])])
    elif kind == "go":                                  # gõ tre/ống tre/thẻ tre: tiếng rỗng
        f0 = rng.uniform(300, 900)
        parts = []
        for _ in range(int(rng.integers(2, 6))):
            k = modal(rng, f0 * rng.uniform(.97, 1.03), (1, 2.756, 5.404), (1, .4, .15), (.12, .05, .03), .3)
            mix_at(k, 0.5 * click(rng, .004, 1500, 6000))
            parts += [k, np.zeros(_n(rng.uniform(.1, .35)))]
        x = np.concatenate(parts)
    elif kind in ("dan", "gio_dat"):                    # đan nan / giỏ sột soạt / giỏ đặt xuống
        dur = rng.uniform(1.0, 2.2) if kind == "dan" else .7
        m = _n(dur)
        imp = np.zeros(m)
        k = int(dur * rng.uniform(25, 60))
        imp[rng.integers(0, m, k)] = rng.uniform(.3, 1, k)
        x = bp(imp, 1500, 5000) * 2.0
        for _ in range(int(dur * 3)):
            L = _n(rng.uniform(.06, .18))
            a = int(rng.uniform(0, max(1, m - L)))
            x[a:a + L] += 0.35 * bp(rng.standard_normal(L), 900, 4500) * env_ar(L, .02, .04)
        if kind == "gio_dat":
            L = _n(.15)
            x[_n(.2):_n(.2) + L] += 1.5 * lp(rng.standard_normal(L), 350) * env_ad(L, .002, .03)
        x += 0.4 * np.pad(stick_slip(rng, .25, 80, 140, [(700, 120, 1), (1600, 200, .5)]), (0, max(0, m - _n(.25))))[:m]
    else:
        return s_tre(rng, "go")
    return peak1(fades(lp(x, 8000)))


def s_tre_note(rng, f):
    """nốt gõ ống tre có cao độ (cho "nhạc tre")."""
    x = modal(rng, f, (1, 2.756, 5.404), (1, .35, .12), (.35, .12, .05), .8, jitter=.002)
    mix_at(x, 0.3 * click(rng, .004, 1200, 5000))
    return peak1(fades(lp(x, 7000)))


# ======================================================================= SFX:vai – vải, cờ
def s_vai(rng, kind="vai"):
    if kind == "co":                                    # cờ/buồm phần phật theo cơn gió
        dur = rng.uniform(2.5, 6.0)
        m = _n(dur)
        ff = rng.uniform(5, 9) * (1 + .35 * ctrl_curve(rng, m, .8, -1, 1))
        flap = np.abs(np.sin(np.pi * np.cumsum(ff) / SR)) ** 3
        gust = ctrl_curve(rng, m, .5, .3, 1.0) * env_ar(m, .4, .8)
        x = bp(rng.standard_normal(m), 250, 3200) * (.25 + flap) * gust
        snaps = np.nonzero(np.diff((flap > .97).astype(int)) == 1)[0]
        L = _n(.02)
        for a in snaps[rng.random(len(snaps)) < .25]:
            k = max(0, min(L, m - a))
            x[a:a + k] += (0.8 * gust[a] * bp(rng.standard_normal(L), 1500, 5000) * env_ad(L, .0005, .004))[:k]
    else:                                               # vải/áo sột soạt: hạt nhiễu
        dur = rng.uniform(.4, 1.5)
        m = _n(dur)
        g = np.zeros(m)
        for _ in range(int(dur * rng.uniform(40, 110))):
            L = _n(rng.uniform(.01, .04))
            a = int(rng.uniform(0, max(1, m - L)))
            g[a:a + L] += np.hanning(L) * rng.uniform(.3, 1)
        x = bp(rng.standard_normal(m), 500, 4500) * g
        for _ in range(int(rng.integers(0, 3))):
            L = _n(.012)
            a = int(rng.uniform(0, max(1, m - L)))
            x[a:a + L] += 1.5 * bp(rng.standard_normal(L), 2000, 6000) * env_ad(L, .0005, .003)
        x *= env_ar(m, .05, .12)
    return peak1(fades(lp(x, 8000)))


# ======================================================================= SFX:go – gỗ, cửa, mõ
def s_go(rng, kind="go"):
    if kind == "keo":
        x = stick_slip(rng, rng.uniform(.5, 1.1), rng.uniform(35, 60), rng.uniform(90, 160),
                       [(rng.uniform(230, 300), 60, 1), (rng.uniform(650, 800), 120, .6), (rng.uniform(1200, 1450), 200, .3)])
    elif kind == "cua":                                 # cửa gỗ: kẽo kẹt + chốt + đóng
        c = stick_slip(rng, rng.uniform(.6, 1.1), 40, 120, [(260, 60, 1), (720, 120, .6), (1350, 200, .3)])
        m = _n(.4)
        thud = lp(rng.standard_normal(m), 300) * env_ad(m, .002, .06) * 1.6
        thud += 0.6 * modal(rng, rng.uniform(150, 260), (1, 2.3, 3.9), (1, .4, .2), (.08, .04, .02), .4)
        latch = modal(rng, rng.uniform(1800, 2600), (1, 2.7), (1, .3), (.03, .015), .08)
        x = np.concatenate([c, np.zeros(_n(.1)), thud, np.zeros(_n(.05)), 0.4 * latch])
    elif kind == "cha":                                 # chà/quét
        dur = rng.uniform(.5, 1.0)
        m = _n(dur)
        x = bp(rng.standard_normal(m), 400, 3000) * (.4 + .6 * ctrl_curve(rng, m, 8)) * env_ar(m, .08, .15)
    elif kind == "mo":                                  # mõ gỗ
        x = modal(rng, rng.uniform(600, 900), (1, 2.9, 5.2), (1, .3, .1), (.09, .04, .02), .3)
        mix_at(x, 0.4 * click(rng, .003, 1500, 6000))
    else:                                               # gỗ chạm/gõ nhẹ: 1–3 tiếng
        f0 = rng.uniform(180, 450)
        parts = []
        for _ in range(int(rng.integers(1, 4))):
            k = modal(rng, f0 * rng.uniform(.95, 1.05), (1, 2.4, 4.1, 6.2), (1, .5, .25, .1), (.06, .035, .02, .012), .2)
            mix_at(k, 0.6 * click(rng, .004, 1000, 5000))
            parts += [k, np.zeros(_n(rng.uniform(.12, .4)))]
        x = np.concatenate(parts)
    return peak1(fades(lp(x, 8000)))


# ======================================================================= SFX:buoc – bước chân
def s_step(rng, surface="dat"):
    m = _n(.25)
    heel = lp(rng.standard_normal(m), 380) * env_ad(m, .002, .025)
    scuff = 0.25 * bp(rng.standard_normal(m), 800, 4000) * env_ad(m, .01, .04)
    x = heel + scuff
    if surface == "go":
        x += 0.7 * modal(rng, rng.uniform(450, 800), (1, 2.4, 4.0), (1, .4, .15), (.04, .02, .01), .25)
    elif surface == "soi":
        imp = np.zeros(m)
        k = int(rng.integers(15, 40))
        imp[rng.integers(0, _n(.07), k)] = rng.uniform(.3, 1, k)
        x += 0.8 * bp(imp, 1500, 6000)
    elif surface == "la":
        x += 0.5 * _crinkle(rng, .25, 300, 1000, 5000)[:m]
    return fades(lp(x, 7000))


def s_buoc(rng, surface="dat"):
    k = int(rng.integers(4, 11))
    step = rng.uniform(.5, .62)
    m = _n(k * step + .3)
    x = np.zeros(m)
    for i in range(k):
        s = s_step(rng, surface) * rng.uniform(.6, 1.0) * (0.8 if i % 2 else 1.0)
        mix_at(x, s, max(0, int((i * step + rng.uniform(-.02, .02)) * SR)))
    return peak1(x)


# ======================================================================= SFX:mai_cheo – mái chèo
def s_cheo(rng):
    """một nhịp chèo: khua nước + xoáy + cọc chèo gỗ + giọt."""
    m = _n(1.8)
    x = np.zeros(m)
    L = _n(.35)
    x[:L] += bp(rng.standard_normal(L), 300, 3000) * env_ad(L, .01, .08)
    L2 = _n(.8)
    a = _n(.08)
    x[a:a + L2] += 0.45 * lp(rng.standard_normal(L2), 1200) * env_ar(L2, .1, .45)
    k = modal(rng, rng.uniform(250, 450), (1, 2.3, 3.8), (1, .4, .15), (.05, .025, .015), .2)
    a = _n(rng.uniform(.9, 1.1))
    x[a:a + len(k)] += 0.5 * k[:max(0, min(len(k), m - a))]
    for _ in range(int(rng.integers(2, 6))):
        D = _n(.03)
        tt = _t(D)
        f = rng.uniform(800, 1600)
        d = np.sin(2 * np.pi * f * (tt + 12 * tt ** 2)) * np.exp(-tt / .008)
        a = int(rng.uniform(1.1, 1.7) * SR)
        x[a:a + D] += 0.2 * d[:max(0, min(D, m - a))]
    return peak1(fades(lp(x, 7000)))


# ======================================================================= MUS – đàn gảy, nhạc tre, sáo chủ đề
PENTA = (1.0, 1.2, 1.333, 1.5, 1.778, 2.0)             # thang ngũ cung như engine/audio.pentatonic_pad
ROOT = 146.83                                           # Re3 – cùng gốc với nền nhạc


def s_gay(rng, f0, kind="day"):
    """đàn gảy cộng hài (không vòng lặp từng mẫu): day = dây trầm mộc; tranh = sáng hơn; bau = đàn bầu luyến."""
    dur = 2.6 if kind != "bau" else 2.2
    m = _n(dur)
    t = _t(m)
    x = np.zeros(m)
    if kind == "bau":
        bend = 1 + 0.06 * np.clip((t - .35) / .4, 0, 1) * np.exp(-np.clip(t - .9, 0, None) * 2)
        vib = 1 + .008 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .5) / .3, 0, 1)
        ph = 2 * np.pi * np.cumsum(f0 * bend * vib) / SR
        for k, a in ((1, 1), (2, .25), (3, .08)):
            x += a * np.sin(k * ph) * np.exp(-t / (1.3 / k ** .5))
        x *= np.minimum(1, t / .005)
    else:
        pos = rng.uniform(.12, .25)
        nh = 10 if kind == "tranh" else 7
        d1 = 1.6 if kind == "tranh" else 1.2
        for k in range(1, nh + 1):
            f = f0 * k * (1 + 0.0004 * k * k)
            if f > 7000:
                break
            a = abs(np.sin(np.pi * k * pos)) / k ** (0.9 if kind == "tranh" else 1.2)
            x += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t / (d1 / (1 + .5 * (k - 1))))
        x *= np.minimum(1, t / .003)
    return peak1(fades(lp(x, 6000), .001, .2))


def s_sao_motif(rng, notes=None, low=False, alt=False):
    """motif sáo chủ đề cố định của series (Re–Sol–La–Sol–Fa–Re); alt: dạng "chủ đề mới/đổi tông" (đi lên rồi
    dừng ở Sol). notes: chỉ thổi n nốt đầu ("ba nốt sáo"). Sáo hơi, rung nhẹ."""
    seq = [(0, .6), (3, .6), (4, 1.2), (3, .6), (1, .6), (0, 1.6)]
    if alt:
        seq = [(3, .6), (4, .6), (5, 1.2), (4, .6), (3, 1.6)]
    if notes is not None:
        seq = seq[:max(1, int(notes))]
        seq[-1] = (seq[-1][0], 1.4)
    base = ROOT * (1 if low else 2)
    fs = np.concatenate([np.full(_n(d), base * PENTA[i]) for i, d in seq])
    m = len(fs)
    sm = np.convolve(fs, np.hanning(_n(.04)) / np.hanning(_n(.04)).sum(), "same")
    sm[:_n(.05)] = fs[:_n(.05)]
    sm[-_n(.05):] = fs[-_n(.05):]
    t = _t(m)
    vib = 1 + .006 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / .5, 0, 1)
    ph = 2 * np.pi * np.cumsum(sm * vib) / SR
    x = np.sin(ph) + .3 * np.sin(2 * ph) + .12 * np.sin(3 * ph)
    x += 0.08 * bp(rng.standard_normal(m), base * .9, base * 3)
    amp = np.ones(m)
    i = 0
    for _, d in seq:                                    # mỗi nốt hơi nhấn nhẹ đầu nốt
        L = _n(d)
        amp[i:i + L] *= 0.85 + 0.15 * np.exp(-_t(L) / .15)
        i += L
    return peak1(fades(lp(x * amp * env_ar(m, .08, .35), 6000)))


# ======================================================================= nền: mưa, lá, côn trùng
def _stereo(rng, fn):
    return np.stack([fn(), fn()], 1)


def rain_bed(rng, n, kinds=("vua",), gain_db=0.0):
    """mưa: rào nhiễu + hạt rơi (xung Poisson lọc) + tiếng tách trên mặt cứng; giot: giọt rơi thưa; sam: sấm xa."""
    k = set(kinds)
    out = np.zeros((n, 2), np.float32)
    has_rain = bool(k & {"nho", "vua", "to"})
    if has_rain:
        heavy = "to" in k
        light = "nho" in k and not heavy
        level = -40.0 if heavy else (-48.0 if light else -44.0)
        rate = 600 if heavy else (130 if light else 320)
        drift = ctrl_curve(rng, n, .1, .75, 1.0)

        def chan():
            hiss = lp(hp(rng.standard_normal(n), 300), 5500) * .5 + lp(rng.standard_normal(n), 900) * .35
            imp = np.zeros(n)
            c = int(n / SR * rate)
            imp[rng.integers(0, n, c)] = np.minimum(rng.lognormal(0, .7, c), 3.0) * rng.choice([-1, 1], c)
            drops = bp(lfilter([1.0], [1, -np.exp(-1 / (.004 * SR))], imp), 1200, 6000) * 0.6
            sig = (hiss + drops) * drift
            if heavy:
                sig += lp(rng.standard_normal(n), 180) * .5
            return sig
        bed = _stereo(rng, chan)
        r = rms_db(bed[:, 0])
        bed *= db(level + gain_db - r)
        out += bed.astype(np.float32)
        plinks = np.zeros((n, 2), np.float32)
        t = rng.uniform(.2, 1.0)
        while t < n / SR - .5:
            p = modal(rng, rng.uniform(1500, 4000), (1, 2.3), (1, .3), (.03, .015), .12)
            place(plinks, p, t, level + 8 + gain_db + rng.uniform(-6, 0), rng.uniform(-.7, .7))
            t += rng.exponential(.6 if heavy else 1.4)
        out += plinks
    if "giot" in k:                                     # giọt nước nhỏ giọt
        t = rng.uniform(.3, 1.5)
        while t < n / SR - .5:
            D = _n(.05)
            tt = _t(D)
            f = rng.uniform(600, 1100)
            d = np.sin(2 * np.pi * f * (tt + 14 * tt ** 2)) * np.exp(-tt / .012) + 0.3 * click(rng, .05, 2000, 6000)[:D]
            place(out, peak1(fades(d)), t, -34 + gain_db + rng.uniform(-6, 0), rng.uniform(-.4, .4))
            t += rng.uniform(.5, 2.2)
    if "sam" in k:                                      # sấm xa: 1–2 lần
        for _ in range(int(rng.integers(1, 3))):
            t = rng.uniform(1.0, max(1.5, n / SR - 7))
            D = _n(rng.uniform(3.5, 6))
            s = lp(rng.standard_normal(D), 220) * env_ar(D, .3, D / SR * .7) * (1 + .5 * ctrl_curve(rng, D, 3))
            place(out, peak1(s), t, -30 + gain_db, rng.uniform(-.3, .3))
    return out


def leaves_bed(rng, n, kinds=("la",), gain_db=0.0):
    """lá theo cơn gió: nhiễu dải + tiếng lách tách; kho: lá khô giòn; lau: lau sậy (trầm, lượn); tre: lá tre;
    co: cỏ (mềm)."""
    k = set(kinds)
    gust = ctrl_curve(rng, n, .18, .15, 1.0) ** 1.5
    lo, hi, crack, level = 700, 5000, 0.5, -48.0
    if "lau" in k:
        lo, hi, crack, level = 300, 2500, 0.15, -47.0
    if "kho" in k:
        crack, level = 1.2, -47.0
    if "tre" in k:
        lo, hi = 500, 4500
    if k == {"co"}:
        lo, hi, crack, level = 400, 3500, 0.2, -50.0

    def chan():
        x = bp(rng.standard_normal(n), lo, hi)
        imp = np.zeros(n)
        c = int(n / SR * 90)
        imp[rng.integers(0, n, c)] = rng.uniform(-1, 1, c)
        x += crack * 6 * bp(imp, 1500, 6000)
        return x * gust
    bed = _stereo(rng, chan)
    bed *= db(level + gain_db - rms_db(bed[:, 0]))
    return bed.astype(np.float32)


def insects_bed(rng, n, kinds=("dem",), gain_db=0.0, frogs=False):
    """dế/côn trùng đêm theo cá thể (mỗi con một tần số/nhịp, lúc kêu lúc nghỉ) + bè xa; ếch nhái nếu có."""
    k = set(kinds)
    light = k == {"nhe"}
    out = np.zeros((n, 2), np.float32)
    dur = n / SR
    if k & {"dem", "nhe"} or not k:
        crick = np.zeros((n, 2), np.float32)
        for _ in range(int(rng.integers(2, 4) if light else rng.integers(3, 6))):
            fc = rng.uniform(3800, 5200)
            pr = rng.uniform(25, 35)
            npul = int(rng.integers(3, 6))
            period = rng.uniform(.4, .9)
            L = _n(.5 / pr)
            tt = _t(L)
            pulse = np.sin(2 * np.pi * fc * tt) * np.sin(np.pi * tt / tt[-1]) ** 2
            chirp = np.concatenate([np.concatenate([pulse, np.zeros(L)]) for _ in range(npul)])
            chirp = fades(chirp)
            pan = rng.uniform(-.8, .8)
            g = rng.uniform(-8, 0)
            act = ctrl_curve(rng, n, .05)
            t = rng.uniform(0, period)
            while t < dur - .3:
                if act[int(t * SR)] > .3:
                    place(crick, chirp, t, g, pan)
                t += period * rng.uniform(.97, 1.03)
        chorus = bp(rng.standard_normal(n), 3800, 5200) * (np.sin(2 * np.pi * 30 * np.arange(n) / SR) ** 2)
        chorus = lp(chorus, 6000)
        cr = crick + 0.12 * np.stack([chorus, np.roll(chorus, 997)], 1) * (np.abs(crick).max() + 1e-9)
        level = (-55.0 if light else -51.0) + gain_db
        cr *= db(level - rms_db(cr[:, 0]))
        out += cr.astype(np.float32)
    if frogs or "ech" in k:
        fr = np.zeros((n, 2), np.float32)
        for _ in range(int(rng.integers(2, 4))):
            f0 = rng.uniform(300, 600)
            prate = rng.uniform(80, 150)
            pan = rng.uniform(-.7, .7)
            t = rng.uniform(.2, 3)
            while t < dur - 1:
                for j in range(int(rng.integers(2, 5))):
                    D = _n(rng.uniform(.1, .25))
                    tt = _t(D)
                    tr = (np.sin(2 * np.pi * prate * tt) > .6).astype(float)
                    c = bp(tr * np.sin(2 * np.pi * f0 * tt), 300, 1500) * env_ar(D, .01, .05)
                    place(fr, peak1(fades(c)), t + j * .3, -36 + gain_db + rng.uniform(-6, 0), pan)
                t += rng.exponential(4) + 1.5
        out += fr
    return out


# ======================================================================= xếp lịch & kết xuất
def schedule(rng, n, gate_ds, rate_pm, ev_len, count=None, gap_only=False, min_gap=0.4, start=0.6, p_under=0.12):
    """chọn mốc sự kiện (giây) trong đoạn dài n mẫu: ưu tiên khoảng lặng lời (gate_ds 100 Hz thấp);
    gap_only: chỉ đặt vào khoảng lặng; count: số sự kiện cố định (một tiếng, hai tiếng…)."""
    dur = n / SR
    span = dur - ev_len - 0.3 - start
    if span <= 0:
        return []
    if count is None:
        lam = rate_pm * dur / 60.0
        count = int(rng.poisson(lam)) if lam > 0 else 0
        if lam >= 0.4:
            count = max(count, 1)
    times = []
    tries = 0
    while len(times) < count and tries < count * 80:
        tries += 1
        t = start + rng.uniform(0, span)
        a, b = int(t * CTRL), int((t + ev_len) * CTRL) + 1
        g = float(gate_ds[a:b].max()) if (gate_ds is not None and a < len(gate_ds) and b > a) else 0.0
        if g > 0.25 and (gap_only or rng.random() > p_under):
            continue
        if any(abs(t - u) < ev_len + min_gap for u in times):
            continue
        times.append(t)
    return sorted(times)


EVENTS = {   # khóa: (hàm tạo theo biến thể, nhịp/phút, độ dài sự kiện ước lượng (s), đỉnh dBFS, chỉ khoảng lặng)
    "bat": (lambda r, v: s_bat(r, v), 3.0, 1.0, -26.0, False),
    "but": (lambda r, v: s_but(r, v), 4.0, 1.6, -29.0, False),
    "chieng": (lambda r, v: s_chieng(r, v), 1.0, 6.0, -25.0, False),
    "hoi_tho": (lambda r, v: s_tho(r, v), 3.0, 2.4, -33.0, True),
    "tre": (lambda r, v: s_tre(r, v), 3.0, 1.2, -28.0, False),
    "vai": (lambda r, v: s_vai(r, v), 4.0, 1.2, -30.0, False),
    "go": (lambda r, v: s_go(r, v), 3.0, 1.0, -27.0, False),
    "buoc": (lambda r, v: s_buoc(r, v), 1.5, 5.0, -30.0, False),
}
PEAK_BY_VARIANT = {("but", "viet"): -31.0, ("but", "lat"): -28.0, ("chieng", "chuong"): -24.0,
                   ("chieng", "chuong_nho"): -28.0, ("tre", "keo"): -29.0, ("tre", "dan"): -30.0,
                   ("vai", "co"): -31.0, ("go", "keo"): -29.0, ("go", "cha"): -31.0, ("go", "mo"): -28.0,
                   ("go", "cua"): -26.0, ("hoi_tho", "dai"): -32.0, ("bat", "rot"): -29.0, ("bat", "dong"): -27.0}
LEN_BY_VARIANT = {("bat", "rot"): 2.6, ("bat", "dong"): 2.2, ("but", "viet"): 2.6, ("chieng", "chuong"): 9.0,
                  ("chieng", "chuong_nho"): 3.0, ("hoi_tho", "dai"): 3.0, ("hoi_tho", "gap"): 4.0, ("vai", "co"): 5.0}


def render_foley(foley, n, seed, gate=None, *, battle=False, music=True, music_gaps_only=False, music_level=-30.5,
                 water=False):
    """kết xuất các lớp tiếng từ spec["foley"] (do film_audio.sound_cues tạo).
    Trả về {"sfx", "amb", "mus", "drums"}: mảng stereo float32 (n, 2).
    gate: đường bao lời 0..1 (n mẫu) để ưu tiên đặt tiếng động vào khoảng lặng.
    music_gaps_only: nhạc tắt khi có lời ("không nhạc khi thoại") – nốt đàn/tre/sáo chỉ rơi vào khoảng lặng."""
    z = lambda: np.zeros((n, 2), np.float32)
    out = {"sfx": z(), "amb": z(), "mus": z(), "drums": z()}
    if not foley:
        return out
    gate_ds = None if gate is None else np.asarray(gate)[::SR // CTRL]
    for key in sorted(foley):
        c = foley[key]
        var = list(c.get("variants") or [])
        gain = float(c.get("gain_db", 0.0))
        rate = float(c.get("rate", 1.0))
        count = c.get("count")
        far = bool(c.get("far"))
        rng = layer_rng(seed, "foley:" + key)
        if key in EVENTS:
            if key == "buoc" and battle:
                continue
            fn, rpm, L, pk, gap_only = EVENTS[key]
            if key == "chieng" and count is None:
                count = max(1, int(round(n / SR / 60.0)))
            if key == "go" and var == ["mo"]:
                rpm = 1.0
            evs = var or [None]
            Lmax = max(LEN_BY_VARIANT.get((key, v), L) for v in evs)
            times = schedule(rng, n, gate_ds, rpm * rate, Lmax, count=count, gap_only=gap_only)
            for i, t in enumerate(times):
                v = evs[i % len(evs)] if len(evs) > 1 and i < len(evs) else evs[int(rng.integers(len(evs)))]
                if key == "bat" and v == "cham" and rng.random() < 0.25:
                    v = "dat"
                if key == "buoc":
                    sig = s_buoc(rng, v or "dat")
                elif key == "go" and v == "mo":
                    hit = s_go(rng, "mo")
                    k = int(rng.integers(4, 9))
                    step = rng.uniform(1.0, 1.3)
                    sig = np.zeros(_n(k * step + .4))
                    for j in range(k):
                        mix_at(sig, hit * (1 if j % 2 == 0 else .8), j * step * SR)
                else:
                    sig = fn(rng, v)
                if far:
                    sig = distant(sig, .8)
                p = PEAK_BY_VARIANT.get((key, v), pk) + gain - (6.0 if far else 0.0)
                pan = rng.uniform(-.45, .45) if key not in ("chieng",) else rng.uniform(-.2, .2)
                place(out["sfx"], sig, t, p, pan)
        elif key == "mai_cheo":
            t = rng.uniform(.5, 3.0)
            per = rng.uniform(2.6, 3.2)
            while t < n / SR - 2.0:
                for j in range(int(rng.integers(5, 11))):
                    if t > n / SR - 2.0:
                        break
                    s = s_cheo(rng)
                    if far:
                        s = distant(s, .85)
                    place(out["sfx"], s, t, -28.0 + gain - (7.0 if far else 0.0) + rng.uniform(-2, 0), -.2 + .1 * (j % 2))
                    t += per * rng.uniform(.95, 1.05)
                t += rng.uniform(6, 16) / max(rate, .3)
        elif key == "chim":
            out["amb"] += birds_bed(rng, n, var or ["ngay"], gain, rate, water)     # "xa" là biến thể
        elif key == "con_trung":
            if battle and set(var) <= {"nhe"}:
                continue
            out["amb"] += insects_bed(rng, n, var or ["dem"], gain, frogs=water and "dem" in var)
        elif key == "mua":
            out["amb"] += rain_bed(rng, n, var or ["vua"], gain)
        elif key == "la":
            out["amb"] += leaves_bed(rng, n, var or ["la"], gain)
        elif key == "drum":
            out["drums"] += drum_track(rng, n, "tran", gain, rate, count)
        elif key == "trong_le":
            for kind in (var or ["le"]):
                out["drums"] += drum_track(rng, n, kind, gain, rate, count)
        elif key in ("dan", "tre_nhac") and music:
            is_dan = key == "dan"
            kinds = var or ["day"]
            per = (6, 12) if is_dan else (5, 10)
            t = rng.uniform(1.0, 4.0)
            phrases = 0
            while t < n / SR - 3.0:
                if count is not None and phrases >= count:
                    break
                quiet = gate_ds is None or float(gate_ds[int(t * CTRL):int((t + 3) * CTRL) + 1].max(initial=0)) < .25
                if quiet or not music_gaps_only:
                    kind = kinds[int(rng.integers(len(kinds)))]
                    nn = 1 if count is not None else int(rng.integers(2, 6) if is_dan else rng.integers(3, 6))
                    for j in range(nn):
                        if is_dan:
                            f = ROOT * 2 * (.5 if kind == "day" else 1.0) * PENTA[int(rng.integers(len(PENTA)))]
                            sig, lvl, dt = s_gay(rng, f, kind), music_level + 2.0, rng.uniform(.45, .9)
                        else:
                            f = ROOT * 4 * PENTA[int(rng.integers(len(PENTA)))]
                            sig, lvl, dt = s_tre_note(rng, f), music_level + 3.0, rng.uniform(.3, .6)
                        place(out["mus"], sig, t + j * dt, lvl + gain + rng.uniform(-3, 0), rng.uniform(-.35, .35))
                    phrases += 1
                t += rng.uniform(*per) / max(rate, .3)
        elif key == "sao" and music:
            mot = s_sao_motif(rng, count, bool(c.get("low")), bool(c.get("variant_alt")))
            ts = schedule(rng, n, gate_ds, 0, len(mot) / SR, count=1, start=1.0, p_under=0.5,
                          gap_only=music_gaps_only)
            for t in ts:
                place(out["mus"], mot, t, music_level + 6.0 + gain, rng.uniform(-.15, .15))
    for k in ("sfx", "amb"):
        x = out[k]
        if np.any(x):
            x = np.stack([lp(hp(x[:, i].astype(np.float64), 30), HF_LP, 4) for i in (0, 1)], 1)
            out[k] = x.astype(np.float32)
    return out
