# -*- coding: utf-8 -*-
"""Dựng cảnh phim KHÔNG phải trận (triều đình, trại, làng, bờ sông, lời dẫn trên phong cảnh,
nhân vật đối thoại) từ kế hoạch đạo diễn + kịch bản văn học ra video (không tiếng).

  python -m engine.film_scene P13 P13-S01 --stills 5,20 --out out/scene_tests/
  python -m engine.film_scene P13 P13-S02 --start-ms 253000 --end-ms 266000 --out out/scene_tests/s02.mp4

Giao diện cho bộ ráp phim:

  render_scene(film_plan, scene_plan, literary_scene, out_mp4, *, res=(1280, 720), fps=24,
               start_ms=None, end_ms=None, cue_timing=None, stills=None) -> dict

- film_plan: screenplay/director/films/Pxx.json; scene_plan: một phần tử "scenes" của nó;
  literary_scene: cảnh cùng id trong screenplay/films/Pxx.json.
- start_ms/end_ms: mốc tuyệt đối trong phim (ms) để dựng một đoạn con của cảnh.
- cue_timing: {cue_id: (start_s, end_s)} theo giây TUYỆT ĐỐI trong phim (cùng đồng hồ với
  voice_cues.start_ms/1000) của tiếng TTS thật → miệng chỉ động khi nhân vật đó nói.
  Nhận cả {cue_id: {"start_s":..,"end_s":..}} hoặc {"start_ms":..,"end_ms":..}.
- stills: danh sách giây TÍNH TỪ đầu đoạn dựng (start_ms hoặc đầu cảnh) → ghi PNG thay video.
  out_mp4 là thư mục (kết thúc bằng '/' hoặc không có đuôi .mp4) thì ghi <thư mục>/<scene>_tXXX.X.png.
- Trả về: duration_s, frames, warnings, shots_rendered (+ out, stills, ms_per_frame).

Chữ trên khung chỉ có: thẻ tựa phim, thẻ tên nhân vật, chú thích địa danh/năm (hud.py). Lời dẫn
và thoại đi file SRT riêng. Không máu me.
"""
import argparse
import copy
import json
import math
import zlib
import os
import random
import re
import subprocess
import sys
import time

import cairo

from .core import clamp, smooth, lerp, mix
from . import hud
from .film_stage import Stage, Grade, LightProfile, load_data, load_asset, ROOT, _box_blur
from .film_cast import Actor, Cue, SpriteBank
from .film_props import props_for, draw_prop
from . import film_map

NV_RE = re.compile(r"^NV\d{3}$")
YEAR_RE = re.compile(r"(?<!\d)(\d{1,4})(?!\d)")

# Tăng tay mỗi khi đổi cách dựng hình (bộ ráp phim dùng trong mã băm checkpoint từng đoạn).
RENDERER_VERSION = "film_scene-2026.12.20-5"

# Biến thể bối cảnh theo cảnh (chỉ đạo sản xuất; kịch bản có trường "setting_variant" thì trường đó thắng).
# Tham số chuyển thẳng vào draw(...) của tài sản BC — xem docs/production/ASSETS_P13.md mục 3.
SCENE_STAGE = {
    "P13-S01": {"variant": "lang"},
    "P13-S02": {"variant": "lau"},
    "P13-S03": {"variant": "calm"},
    "P13-S04": {"variant": "calm"},
    "P13-S06": {"variant": "calm"},
    "P13-S07": {"variant": "lau"},
    "P13-S09": {"variant": "noi_that", "den": True},
}
# Đổi bối cảnh từ một nhịp trở đi: (cảnh, chữ trong nhịp) → (BC, tham số). Kịch bản có trường
# "setting" ở nhịp (director beat) thì trường đó thắng.
BEAT_STAGE = {
    ("P13-S11", "Hoa Lư"): ("BC24", {}),
}


def _ease(u):
    u = clamp(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def _years(text):
    out = []
    for m in YEAR_RE.finditer(text or ""):
        y = int(m.group(1))
        if 40 <= y <= 1900 and str(y) not in out and (y >= 100 or "năm" in (text or "").lower()):
            out.append(str(y))
    return out


def _short_place(name):
    return re.split(r"\s+[–-]\s+|,", name or "")[0].strip()


FICTION_TEXT = "Cảnh tái dựng · lời thoại hư cấu"


def fiction_tag(ctx, W, H, text, a):
    """nhãn hư cấu nhỏ góc trên phải, đọc được ở 360p, không che mặt (khung cận đặt đầu ≥ 0,10H)."""
    if a <= 0:
        return
    ctx.save()
    ctx.select_font_face("DejaVu Sans", 0, 1)
    fs = max(11.0, H * 0.031)
    ctx.set_font_size(fs)
    e = ctx.text_extents(text)
    pad = fs * 0.5
    w, h = e.x_advance + 2 * pad, fs * 1.6
    x, y = W - W * 0.022 - w, H * 0.028
    r = h * 0.25
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()
    ctx.set_source_rgba(0.06, 0.04, 0.03, 0.62 * a)
    ctx.fill_preserve()
    ctx.set_line_width(max(1.0, H * 0.0018))
    ctx.set_source_rgba(0.98, 0.86, 0.55, 0.55 * a)
    ctx.stroke()
    ctx.move_to(x + pad, y + h * 0.5 + (e.height / 2) - (e.height + e.y_bearing))
    ctx.set_source_rgba(1.0, 0.95, 0.82, a)
    ctx.show_text(text)
    ctx.restore()


# ---------------------------------------------------------------- kế hoạch shot
def timeline(ctx, W, H, years, tt, a):
    """trục năm dự phòng (khi không có tài sản GFX_TL) ở nửa trên khung, chừa chỗ phụ đề: đường kẻ
    mọc dần, mốc năm hiện lần lượt (đọc được ở 360p)."""
    if a <= 0 or not years:
        return
    ys = sorted({int(y) for y in years})
    x0, x1, y = W * 0.14, W * 0.86, H * 0.30
    lo, hi = ys[0], ys[-1]
    pos = [(x0 + x1) / 2] if hi == lo else [x0 + (x1 - x0) * (v - lo) / (hi - lo) for v in ys]
    if len(pos) > 1 and min(b - a_ for a_, b in zip(pos, pos[1:])) < 0.11 * W:
        pos = [x0 + (x1 - x0) * i / (len(ys) - 1) for i in range(len(ys))]
    ctx.save()
    fs = max(12.0, 0.052 * H)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(fs)
    bx0, bx1, by0, by1 = W * 0.09, W * 0.91, y - fs * 2.0, y + fs * 0.9
    r = fs * 0.45
    ctx.new_path()
    ctx.arc(bx0 + r, by0 + r, r, math.pi, 1.5 * math.pi); ctx.arc(bx1 - r, by0 + r, r, 1.5 * math.pi, 0)
    ctx.arc(bx1 - r, by1 - r, r, 0, 0.5 * math.pi); ctx.arc(bx0 + r, by1 - r, r, 0.5 * math.pi, math.pi)
    ctx.close_path()
    ctx.set_source_rgba(0.03, 0.03, 0.05, 0.50 * a); ctx.fill()
    grow = smooth(clamp(tt / 1.6, 0.0, 1.0))
    ctx.move_to(x0 - W * 0.02, y); ctx.line_to(x0 - W * 0.02 + (x1 - x0 + W * 0.04) * grow, y)
    ctx.set_line_width(max(2.0, 0.006 * H)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(0.95, 0.80, 0.45, 0.95 * a); ctx.stroke()
    for i, (v, x) in enumerate(zip(ys, pos)):
        k = smooth(clamp((tt - 0.5 - 0.55 * i) / 0.45, 0.0, 1.0))
        if k <= 0:
            continue
        ctx.arc(x, y, 0.013 * H * (0.6 + 0.4 * k), 0, math.tau)
        ctx.set_source_rgba(1.0, 0.90, 0.60, a * k); ctx.fill()
        s = str(v)
        e = ctx.text_extents(s)
        ctx.move_to(x - e.x_advance / 2, y - fs * 0.55 - (1 - k) * fs * 0.3)
        ctx.set_source_rgba(1.0, 0.97, 0.88, a * k); ctx.show_text(s)
    ctx.restore()


def _pieces(raw):
    """mốc từng đoạn TTS trong cue_timing: [{"text", "start_ms", "end_ms"}] hoặc start_s/end_s → [(câu, t0, t1)]."""
    out = []
    for p in raw or []:
        try:
            if "start_ms" in p:
                a, b = p["start_ms"] / 1000.0, p["end_ms"] / 1000.0
            else:
                a, b = float(p["start_s"]), float(p["end_s"])
        except (KeyError, TypeError, ValueError):
            continue
        if b > a:
            out.append((p.get("text", ""), a, b))
    return out or None


class Shot:
    def __init__(self, d, beat, bi, si):
        self.id = d.get("id", f"shot{bi}-{si}")
        self.t0 = d["start_ms"] / 1000.0
        self.t1 = d["end_ms"] / 1000.0
        self.camera = d.get("camera", "wide")
        self.move = d.get("move", "lock")
        self.fp = d.get("framing_profile", "context")
        self.pp = d.get("performance_profile", "context")
        self.cands = list(d.get("visible_dialogue_candidates") or [])
        self.cue_ids = list(d.get("voice_cues") or [])
        self.cut_in = d.get("cut_in", "cut")
        self.beat = beat
        self.beat_text = (beat or {}).get("source_beat", "") or ""
        self.bi, self.si = bi, si
        self.mode = "stage"
        self.subject = None
        self.subjects = []
        self.prop = None
        self.poi = None
        self.follow = False
        self.cam0 = self.cam1 = None
        self.anchor = None
        self.comp = None
        self.look_far = False
        self.title = None
        self.caption = None
        self.variant = 0
        self.hide = set()
        self.map = None          # (module, preset, t_bắt_đầu_nhịp) cho shot bản đồ
        self.stage_key = None
        self.gfx = None          # (module, kwargs, t0, t1) trục năm của tài sản GFX_TL
        self.timeline = None     # (t_bắt_đầu_nhịp, [năm…]) cho trục năm
        self.force = None        # (vai, NV, cỡ) khi chuỗi thoại được cắt lại theo mốc lời: spk/spk2/react/two
        self.pair = []           # hai người của khung đôi trong chuỗi thoại
        self.sub = 0             # thứ tự mảnh trong shot gốc của kịch bản đạo diễn (0 = mảnh đầu)
        self.map_role = "only"   # vị trí shot trong nhịp sơ đồ: first / mid / last / only
        self.map_anim = None     # film_map.RiverMap khi sơ đồ có khu cọc + lòng sông

    @property
    def dur(self):
        return max(1e-3, self.t1 - self.t0)


# ---------------------------------------------------------------- đời sống nền
class Ambient:
    """Thuyền dân chèo xa, cò, chim bay, sương trôi, lấp lánh mặt nước, mưa, bụi trong nắng."""

    def __init__(self, stage, light, seed=1):
        self.st, self.L = stage, light
        W, H = stage.W, stage.H
        rng = random.Random(seed * 7919 + 13)
        kits = load_data("kits")
        self.kit = dict(kits.get("K28", {}))
        self.boat_mod, _ = load_asset("props", "CV16")
        self.bird_mod, _ = load_asset("animals", "CV11")
        self.cache = {}
        self.boats, self.egrets, self.glints = [], [], []
        hz = (getattr(stage.mod, "META", {}) or {}).get("horizon_ratio", 0.48) if stage.mod else 0.5
        self.hz = hz * H
        if stage.water and not stage.interior:
            y0, y1 = stage.water
            yf = stage.clean_line("far", 0.035)
            # thuyền thứ hai chỉ khi có dải nước trống đủ xa mép bờ gần (tránh bị tiền cảnh che khi zoom)
            ntop = stage.near_top_at(-stage.m, W + stage.m)
            yn = stage.clean_line("near", 0.06, limit=ntop - 0.14 * H)
            lines = [(yf, 0.55)]
            if yn is not None and yf is not None and yn - yf > 0.10 * H and stage.clutter_at(yn, 0.06) < 0.12:
                lines.append((yn, 0.9))
            for i, (yy, sc) in enumerate(lines):
                if yy is None:
                    continue
                self.boats.append(dict(
                    y=yy, s=sc * (0.7 + 0.6 * (yy - y0) / max(1.0, y1 - y0)),
                    x0=rng.uniform(-0.1, 0.9) * W, v=(1 if i == 0 else -1) * W * rng.uniform(0.008, 0.013),
                    ph=rng.random()))
            ye = stage.clean_line("near", 0.045) or (y1 - 0.04 * H)
            for i in range(3):
                ex = (0.12 + 0.3 * i + rng.uniform(-0.06, 0.06)) * W
                top = stage.near_top_at(ex - 0.10 * W, ex + 0.10 * W)
                ey = min(ye, top - 0.07 * H) - rng.uniform(0.0, 0.012) * H
                if ey < y0 + 0.25 * (y1 - y0):
                    continue
                self.egrets.append(dict(x=ex, y=ey, s=rng.uniform(0.8, 1.1), ph=rng.random(),
                                        face=rng.choice((-1, 1))))
            for i in range(46):
                self.glints.append((rng.random(), rng.random(), rng.uniform(1.2, 3.2), rng.random() * 6.28))
        self.anchor = None
        self.show_egrets = True
        self.birds = [(rng.uniform(-0.04, 0.04), rng.uniform(-0.02, 0.02), rng.random()) for _ in range(6)]
        self.bird_y = rng.uniform(0.10, 0.22) * H
        self.mist = self._mist() if (light.mist or light.overcast >= 0.3) and not stage.interior else None
        self.motes = [(rng.random(), rng.random(), rng.uniform(0.6, 1.6), rng.random()) for _ in range(40)] \
            if stage.interior or light.rays else []
        self.rain = [(rng.random(), rng.random(), rng.uniform(0.7, 1.3)) for _ in range(160)] if light.rain else []

    def _mist(self):
        W, H = self.st.W, self.st.H
        w, h = int(W * 1.6), int(H * 0.22)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(s)
        rng = random.Random(4)
        col = mix(self.L.key, (0.92, 0.94, 0.96), 0.7)
        for i in range(40):
            x, y = rng.random() * w, h * (0.35 + 0.3 * rng.random())
            r = H * rng.uniform(0.05, 0.12)
            g = cairo.RadialGradient(x, y, 0, x, y, r)
            g.add_color_stop_rgba(0, *col, 0.20)
            g.add_color_stop_rgba(1, *col, 0.0)
            c.save(); c.translate(x, y); c.scale(3.0, 1.0); c.translate(-x, -y)
            c.arc(x, y, r, 0, math.tau); c.set_source(g); c.fill(); c.restore()
        s.flush()
        return s

    # -- sprite đạo cụ/động vật nhỏ, cache theo pha
    def _sprite(self, kind, mod, anim, ph, k, flip):
        q = math.ceil(math.log2(max(k, 0.05)) * 4) / 4.0
        kk = 2.0 ** q
        nph = round(ph * 12) % 12
        key = (kind, anim, nph, q, flip)
        hit = self.cache.get(key)
        if hit:
            return hit
        rec = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
        rc = cairo.Context(rec)
        try:
            if mod is None:
                raise RuntimeError("thiếu")
            if kind == "boat":
                mod.draw(rc, self.kit, anim, nph / 12.0)
            else:
                mod.draw(rc, {}, anim, nph / 12.0)
        except Exception:  # noqa: BLE001
            self.cache[key] = None
            return None
        x, y, w, h = rec.ink_extents()
        W, Hh = int(w * kk) + 4, int(h * kk) + 4
        if W < 2 or Hh < 2 or W > 3000 or Hh > 3000:
            self.cache[key] = None
            return None
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh)
        c = cairo.Context(s)
        if flip:
            c.translate(W, 0); c.scale(-1, 1)
        c.translate(2 - x * kk, 2 - y * kk); c.scale(kk, kk)
        c.set_source_surface(rec, 0, 0); c.paint()
        # hòa vào khí quyển xa: phủ màu chân trời
        c.identity_matrix(); c.set_operator(cairo.OPERATOR_ATOP)
        c.set_source_rgba(*mix(self.L.amb, (0.8, 0.84, 0.88), 0.5), 0.28); c.paint()
        s.flush()
        ox = (W - (2 - x * kk)) if flip else (2 - x * kk)
        val = (s, ox, 2 - y * kk, kk)
        if len(self.cache) > 400:
            self.cache.clear()
        self.cache[key] = val
        return val

    def boat_pos(self, b, t):
        W = self.st.W
        if self.anchor is not None and self.anchor[0] is b:
            _, tm, xm = self.anchor
            return xm + b["v"] * (t - tm), b["y"]
        span = W + 2 * self.st.m + 0.3 * W
        x = (b["x0"] + b["v"] * t) % span - self.st.m - 0.15 * W
        return x, b["y"]

    def draw_sky(self, ctx, cam, t):
        st = self.st
        if st.interior:
            return
        per = 46.0
        u = (t % per) / per
        if u > 0.55:
            return
        f = u / 0.55
        lcx, lcy, zd = st.plane(cam, 0.08)
        bx = -0.1 * st.W + f * 1.2 * st.W
        for i, (dx, dy, ph) in enumerate(self.birds):
            x = bx + dx * st.W - i * 0.02 * st.W
            y = self.bird_y + dy * st.H + 4 * math.sin(t * 0.9 + i)
            sx, sy, z = st.project(cam, x, y, 0.08)
            s = st.H * 0.008 * z
            flap = math.sin(t * 9 + ph * 6.28)
            ctx.move_to(sx - s * 1.6, sy - s * 0.6 * flap)
            ctx.curve_to(sx - s * 1.0, sy - s * 0.5, sx - s * 0.4, sy - s * 0.2, sx, sy)
            ctx.curve_to(sx + s * 0.4, sy - s * 0.2, sx + s * 1.0, sy - s * 0.5, sx + s * 1.6, sy - s * 0.6 * flap)
            ctx.set_line_width(max(1.0, s * 0.35))
            ctx.set_source_rgba(0.12, 0.12, 0.15, 0.75)
            ctx.stroke()

    def draw_far(self, ctx, cam, t):
        if self.mist is None:
            return
        st = self.st
        sx, sy, z = st.project(cam, 0, self.hz, 0.32)
        w = self.mist.get_width()
        for k, (sp, a) in enumerate(((7.0, 0.85), (-4.5, 0.6))):
            off = (t * sp * st.W / 1280.0 + k * 400) % w
            ctx.save()
            ctx.translate(st.W / 2, sy)
            ctx.scale(z, z)
            ctx.translate(-st.W / 2 - off - (cam[0] - st.W / 2) * 0.32, -self.mist.get_height() * (0.5 + 0.12 * k))
            for rep in (0, w):
                ctx.set_source_surface(self.mist, rep - w * 0.3, 0)
                ctx.paint_with_alpha(a * (0.5 + 0.5 * min(1.0, self.L.overcast + (0.5 if self.L.mist else 0))))
            ctx.restore()

    def draw_mid(self, ctx, cam, t):
        st, W, H = self.st, self.st.W, self.st.H
        d = Stage.DEPTH["mid"]
        # lấp lánh mặt nước phía nắng
        if self.glints and st.water:
            y0, y1 = st.water
            side = self.L.side
            amp = 0.45 if self.L.overcast > 0.4 else 0.9
            for (u, v, sp, ph) in self.glints:
                x = W * (0.5 + side * (0.05 + 0.5 * u) * (0.6 + 0.4 * v)) if u < 0.75 else W * u
                y = y0 + (y1 - y0) * (0.05 + 0.9 * v)
                a = max(0.0, math.sin(t * sp + ph)) ** 6 * amp
                if a < 0.03:
                    continue
                sx, sy, z = st.project(cam, x, y, d)
                ctx.save(); ctx.translate(sx, sy); ctx.scale(H * 0.006 * z * (0.6 + v), H * 0.0013 * z)
                ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
                ctx.set_source_rgba(1.0, 0.97, 0.86, a); ctx.fill()
        for b in self.boats:
            x, y = self.boat_pos(b, t)
            sx, sy, z = st.project(cam, x, y, d)
            k = (0.11 * W / 261.0) * b["s"] * z
            spr = self._sprite("boat", self.boat_mod, "row", (t * 0.45 + b["ph"]) % 1.0, k, b["v"] < 0)
            if spr is None:
                continue
            s, ox, oy, kk = spr
            if sx + s.get_width() < -50 or sx - s.get_width() > W + 50:
                continue
            dk = k / kk
            ctx.save(); ctx.translate(sx, sy + math.sin(t * 1.3 + b["ph"] * 6) * 1.2 * z); ctx.scale(dk, dk)
            ctx.set_source_surface(s, -ox, -oy); ctx.paint(); ctx.restore()
        for e in self.egrets if self.show_egrets else ():
            sx, sy, z = st.project(cam, e["x"], e["y"], d)
            k = (0.022 * H / 80.0) * e["s"] * z * 2.2
            spr = self._sprite("egret", self.bird_mod, "idle", (t * 0.12 + e["ph"]) % 1.0, k, e["face"] < 0)
            if spr is None:
                continue
            s, ox, oy, kk = spr
            dk = k / kk
            ctx.save(); ctx.translate(sx, sy); ctx.scale(dk, dk)
            ctx.set_source_surface(s, -ox, -oy); ctx.paint(); ctx.restore()
            for r in range(2):
                ph = (t * 0.4 + e["ph"] + r * 0.5) % 1.0
                ctx.save(); ctx.translate(sx, sy); ctx.scale(H * 0.03 * z * (0.4 + ph), H * 0.006 * z * (0.4 + ph))
                ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
                ctx.set_line_width(max(0.8, H * 0.0015 * z)); ctx.set_source_rgba(0.95, 0.97, 1.0, 0.35 * (1 - ph)); ctx.stroke()

    def draw_front(self, ctx, cam, t):
        W, H = self.st.W, self.st.H
        if self.motes:
            side = self.L.side
            for (u, v, sp, ph) in self.motes:
                x = ((u + t * 0.004 * sp) % 1.0) * W
                y = ((v + t * 0.006 * sp + 0.02 * math.sin(t * 0.5 + ph * 6)) % 1.0) * H
                lit = 0.5 + 0.5 * (1 - abs(x / W - (0.25 if side < 0 else 0.75)) * 2)
                a = 0.25 * lit * (0.5 + 0.5 * math.sin(t * 1.7 + ph * 9))
                if a < 0.03:
                    continue
                ctx.arc(x, y, H * 0.0022 * sp, 0, math.tau)
                ctx.set_source_rgba(*mix(self.L.key, (1, 1, 1), 0.5), a); ctx.fill()
        if self.rain:
            ctx.set_line_width(max(1.0, H / 720.0))
            for (u, v, sp) in self.rain:
                x = (u * W * 1.2 + t * 90 * sp) % (W * 1.2) - 0.1 * W
                y = (v * H + t * H * 1.6 * sp) % (H * 1.1) - 0.05 * H
                ctx.move_to(x, y); ctx.line_to(x - H * 0.012, y + H * 0.05)
            ctx.set_source_rgba(0.80, 0.85, 0.92, 0.22); ctx.stroke()


# ---------------------------------------------------------------- bộ dựng cảnh
class SceneRenderer:
    def __init__(self, film_plan, scene_plan, literary_scene, W, H, fps, cue_timing=None, warnings=None):
        self.film = film_plan or {}
        self.sp = scene_plan
        self.ls = literary_scene or {}
        self.W, self.H, self.fps = W, H, fps
        self.warn = warnings if warnings is not None else []
        self.scene_t0 = scene_plan["start_ms"] / 1000.0
        self.scene_t1 = scene_plan["end_ms"] / 1000.0
        sid = scene_plan.get("setting") or self.ls.get("setting") or ""
        settings = load_data("settings")
        self.setting = settings.get(sid, {})
        self.light_text = self.ls.get("light") or scene_plan.get("source_light") or ""
        seed = sum(map(ord, scene_plan.get("id", "x"))) % 997 + 1
        self.seed = seed
        sv = scene_plan.get("setting_variant") or self.ls.get("setting_variant")
        if isinstance(sv, str):
            sv = {"variant": sv}
        opts = sv if isinstance(sv, dict) else SCENE_STAGE.get(scene_plan.get("id", ""), {})
        self._sets = {}
        self.main_key = (sid, tuple(sorted(opts.items())))
        self._use(self.main_key)
        self.bank = SpriteBank(self.light)
        self.bank.warn = self.warn
        self.char_h = 0.34 * H
        self._build_cues(cue_timing)
        label = (self.ls.get("label") or scene_plan.get("label") or "").lower()
        self.fiction_scene = label == "dramatization"
        self.fiction_windows = [(c.t0, c.t1) for c in self.cues if c.fiction]
        self._build_cast()
        self._build_shots()
        self._dof = None
        self.shots_rendered = []

    # ------------------------------------------------ bối cảnh (có thể đổi theo nhịp)
    def _use(self, key):
        """chọn bộ (sân khấu, ánh sáng, chỉnh màu, đời sống nền) cho bối cảnh key=(BC, tham số)."""
        if getattr(self, "_cur_key", None) == key:
            return
        hit = self._sets.get(key)
        if hit is None:
            sid, opts = key[0], dict(key[1])
            info = load_data("settings").get(sid, {})
            light = LightProfile(self.light_text, info)
            st = Stage(sid, self.W, self.H, light, self.warn, self.seed, opts)
            meta = getattr(st.mod, "META", {}) if st.mod else {}
            grade = Grade(self.W, self.H, light, horizon=meta.get("horizon_ratio", 0.48), interior=st.interior)
            hit = (st, light, grade, Ambient(st, light, self.seed), info)
            self._sets[key] = hit
        self.stage, self.light, self.grade, self.ambient, self.setting_info = hit
        self._cur_key = key
        self._dof = None

    def _beat_keys(self):
        """khóa bối cảnh cho từng nhịp (đổi từ nhịp khớp BEAT_STAGE hoặc có trường 'setting')."""
        keys, cur = [], self.main_key
        sid = self.sp.get("id", "")
        for b in self.sp.get("beats") or []:
            text = b.get("source_beat", "") or ""
            if b.get("setting"):
                o = b.get("setting_variant") or {}
                o = {"variant": o} if isinstance(o, str) else o
                cur = (b["setting"], tuple(sorted(o.items())))
            else:
                for (scene, words), (bc, o) in BEAT_STAGE.items():
                    if scene == sid and words.lower() in text.lower():
                        cur = (bc, tuple(sorted(o.items())))
            keys.append(cur)
        return keys

    # ------------------------------------------------ thoại
    def _build_cues(self, cue_timing):
        cue_timing = cue_timing or {}
        cues = []
        src = self.sp.get("voice_cues") or []
        if not src:
            for i, ln in enumerate(self.ls.get("lines") or []):
                src.append({"vid": f"{self.sp.get('id')}-L{i + 1:02d}", "speaker": ln.get("speaker"),
                            "start_ms": int(ln.get("start", 0) * 1000), "end_ms": int(ln.get("end", 0) * 1000),
                            "text": ln.get("text", ""), "label": ln.get("label", "")})
        for c in src:
            spk = c.get("speaker") or ""
            t0, t1 = c.get("start_ms", 0) / 1000.0, c.get("end_ms", 0) / 1000.0
            ov = cue_timing.get(c.get("vid"))
            pieces = None
            if ov is not None:
                if isinstance(ov, dict):
                    if "start_ms" in ov:
                        t0, t1 = ov["start_ms"] / 1000.0, ov["end_ms"] / 1000.0
                    else:
                        t0, t1 = float(ov.get("start_s", t0)), float(ov.get("end_s", t1))
                    pieces = _pieces(ov.get("pieces"))
                else:
                    t0, t1 = float(ov[0]), float(ov[1])
            cue = Cue(c.get("vid"), spk, t0, t1, c.get("text", ""), pieces=pieces)
            lab = (c.get("label") or "").lower()
            if not lab:
                # tìm nhãn ở dòng văn học trùng giờ bắt đầu và người nói
                for ln in self.ls.get("lines") or []:
                    if ln.get("speaker") == spk and abs(float(ln.get("start", -99)) - c.get("start_ms", 0) / 1000.0) < 0.6:
                        lab = (ln.get("label") or "").lower()
                        break
            cue.fiction = "hư cấu" in lab
            cues.append(cue)
        self.cues = cues
        self.cue_by_id = {c.id: c for c in cues}

    # ------------------------------------------------ diễn viên và chặn vị trí
    def _name_variants(self, nid):
        info = load_data("characters").get(nid, {})
        name = info.get("ten", "")
        vs = []
        for part in re.split(r"[()]", name):
            part = part.strip()
            if len(part) >= 4:
                vs.append(part)
                ws = part.split()
                if len(ws) >= 3:
                    vs.append(" ".join(ws[:2]))
        return [v.lower() for v in vs]

    def _mentions(self, text, pool):
        s = (text or "").lower()
        out = []
        for nid in pool:
            if any(v and v in s for v in self._name_variants(nid)):
                out.append(nid)
        return out

    def _build_cast(self):
        film_nv = [a for a in (self.film.get("asset_ids") or []) if NV_RE.match(a)]
        order = []
        for c in sorted(self.cues, key=lambda c: c.t0):
            if NV_RE.match(c.speaker) and c.speaker not in order:
                order.append(c.speaker)
        for b in self.sp.get("beats") or []:
            for sh in b.get("shots") or []:
                for nid in sh.get("visible_dialogue_candidates") or []:
                    if NV_RE.match(nid) and nid not in order:
                        order.append(nid)
        self.actors = {}
        for i, nid in enumerate(order):
            self.actors[nid] = Actor(nid, warnings=self.warn, order=i)
        self.scene_cast = list(order)
        # nhân vật được nhắc tên trong nhịp (xuất hiện minh họa khi lời dẫn kể)
        pool = film_nv + [k for k in load_data("characters") if k not in film_nv] if False else film_nv
        self.beat_cast = {}
        for bi, b in enumerate(self.sp.get("beats") or []):
            ids = [n for n in self._mentions(b.get("source_beat", ""), pool) if n not in self.scene_cast]
            self.beat_cast[bi] = ids
            for nid in ids:
                if nid not in self.actors:
                    self.actors[nid] = Actor(nid, warnings=self.warn, order=len(self.actors))
        # quân lính (lời hô tập thể)
        self.troop = []
        if any(c.speaker == "Quân lính" for c in self.cues):
            kit = next((a for a in (self.film.get("asset_ids") or []) if re.match(r"^K\d+$", a) and a != "K28"), "K10")
            for i in range(6):
                a = Actor(f"TROOP{i}", kit_id=kit, group=True, order=100 + i, unit=("spear", "sword", "bow")[i % 3])
                a.x = 0.16 + 0.68 * i / 5
                a.depth = 1.0
                a.facing = 1 if a.x < 0.5 else -1
                a.cues = [c for c in self.cues if c.speaker == "Quân lính"]
                self.troop.append(a)
        for nid, a in self.actors.items():
            a.cues = [c for c in self.cues if c.speaker == nid]
        n = len(self.scene_cast)
        slots = {1: [0.42], 2: [0.385, 0.615], 3: [0.29, 0.50, 0.71], 4: [0.22, 0.41, 0.60, 0.79]}
        xs = slots.get(n) or [0.15 + 0.7 * i / max(1, n - 1) for i in range(n)]
        for i, nid in enumerate(self.scene_cast):
            a = self.actors[nid]
            a.x = xs[i]
            a.facing = 1 if a.x <= 0.5 else -1
            if n == 1:
                a.facing = 1
        for bi, ids in self.beat_cast.items():
            for j, nid in enumerate(ids):
                a = self.actors[nid]
                if n == 0:
                    a.x, a.facing = (0.42, 1) if j == 0 else (0.62, -1)
                else:
                    a.x, a.facing = (0.80 - 0.12 * j, -1)

    def visible_actors(self, t, bi):
        ids = list(self.scene_cast) + list(self.beat_cast.get(bi, []))
        return [self.actors[i] for i in ids]

    # ------------------------------------------------ shot
    def _build_shots(self):
        shots = []
        for bi, b in enumerate(self.sp.get("beats") or []):
            for si, d in enumerate(b.get("shots") or []):
                shots.append(Shot(d, b, bi, si))
        shots.sort(key=lambda s: s.t0)
        if not shots:
            shots = [Shot({"id": self.sp.get("id", "") + "-AUTO", "start_ms": self.sp["start_ms"],
                           "end_ms": self.sp["end_ms"], "camera": "wide", "move": "slow_reframe",
                           "framing_profile": "space"}, None, 0, 0)]
        # lấp khe hở thời gian bằng shot liền kề
        for i in range(len(shots) - 1):
            if shots[i].t1 < shots[i + 1].t0:
                shots[i].t1 = shots[i + 1].t0
        shots[0].t0 = min(shots[0].t0, self.scene_t0)
        shots[-1].t1 = max(shots[-1].t1, self.scene_t1)
        shots = self._recut_dialogue(shots)
        self.shots = shots
        self._map_anims = {}
        bkeys = self._beat_keys()
        for s in shots:
            s.stage_key = bkeys[s.bi] if 0 <= s.bi < len(bkeys) else self.main_key
        self._mark_timelines(shots)
        for i, s in enumerate(shots):
            self._use(s.stage_key)
            self._plan(s, i)
        self._use(self.main_key)
        # thẻ tựa / chú thích địa danh (đầu cảnh và mỗi lần đổi bối cảnh giữa cảnh)
        self.title_card = None
        if self.scene_t0 < 1.0 and self.film.get("title"):
            self.title_card = (self.scene_t0 + 1.0, 6.5, self.film["title"], "Sử Việt 2D")
        settings = load_data("settings")
        self.place_captions = []
        prev_sid = None
        for i, sh in enumerate(shots):
            sid = (sh.stage_key or self.main_key)[0]
            if sid == prev_sid:
                continue
            prev_sid = sid
            cap_t = sh.t0 + (8.5 if (i == 0 and self.title_card) else 1.2)
            # không chồng lên trục năm / bản đồ
            for sh2 in shots[i:]:
                if sh2.t1 <= cap_t:
                    continue
                if sh2.mode == "map" or sh2.gfx or sh2.timeline:
                    cap_t = max(cap_t, sh2.t1 + 1.0)
                else:
                    break
            place = _short_place(settings.get(sid, {}).get("ten", ""))
            if not place or cap_t + 5.0 > self.scene_t1:
                continue
            # năm: chỉ khi nhịp lúc hiện chú thích ghi đúng một năm (phim đầu: năm trong tựa phim)
            cur = next((x for x in shots if x.t0 <= cap_t < x.t1), sh)
            end = next((x for x in shots if x.t0 <= cap_t + 5.0 < x.t1), cur)
            if (cur.stage_key or self.main_key)[0] != sid or (end.stage_key or self.main_key)[0] != sid:
                continue        # bối cảnh đã đổi trước khi chú thích kịp hiện hết
            yrs = _years(cur.beat_text)
            if not yrs and i == 0 and self.scene_t0 < 1.0:
                yrs = _years(self.film.get("title", ""))
            txt = place + (f" · {yrs[0]}" if len(yrs) == 1 else "")
            self.place_captions.append((cap_t, 5.0, txt))
        self.place_caption = self.place_captions[0] if self.place_captions else None

    # ------------------------------------------------ cắt lại chuỗi thoại theo mốc lời
    MAX_DIALOGUE_SHOT = 6.5
    MIN_DIALOGUE_SHOT = 1.8

    def _is_dialogue(self, s):
        if s.fp == "graphic" or s.camera == "high":
            return False
        if any(c in self.actors for c in s.cands):
            return True
        return any(c.speaker in self.actors and c.t1 > s.t0 + 0.3 and c.t0 < s.t1 - 0.3 for c in self.cues)

    def _recut_dialogue(self, shots):
        """thoại: không giữ một khung quá ~6,5 s. Chuỗi shot thoại liền nhau trong cùng nhịp được cắt lại
        theo mốc lời thật (cue_timing): khung người nói khi người đó nói, người nghe phản ứng / khung đôi
        lúc lặng, lời dài thì xen khung đôi (vẫn thấy người nói)."""
        out, i = [], 0
        while i < len(shots):
            if not self._is_dialogue(shots[i]):
                out.append(shots[i])
                i += 1
                continue
            j = i
            while j + 1 < len(shots) and shots[j + 1].bi == shots[i].bi and self._is_dialogue(shots[j + 1]):
                j += 1
            run = shots[i:j + 1]
            if max(x.dur for x in run) <= self.MAX_DIALOGUE_SHOT + 0.3:
                out.extend(run)
            else:
                out.extend(self._recut_run(run))
            i = j + 1
        return out

    def _recut_run(self, run):
        T0, T1 = run[0].t0, run[-1].t1
        MIN, MAX = self.MIN_DIALOGUE_SHOT, self.MAX_DIALOGUE_SHOT
        cues = sorted((c for c in self.cues if c.speaker in self.actors and c.t1 > T0 + 0.2 and c.t0 < T1 - 0.2),
                      key=lambda c: c.t0)
        marks = sorted([(c.t0 - 0.3, 1) for c in cues] + [(c.t1 + 0.5, 0) for c in cues])
        pts = []
        for k, (p, kind) in enumerate(marks):
            # lời sau bắt đầu ngay sau khi lời trước dứt → chỉ cắt một lần, ngay trước người nói mới
            if kind == 0 and any(kd == 1 and 0 <= q - p < MIN for q, kd in marks[k + 1:k + 3]):
                continue
            pts.append(p)
        cuts = [T0]
        for p in pts:
            if p - cuts[-1] >= MIN and T1 - p >= MIN:
                cuts.append(p)
        cuts.append(T1)
        spans = []
        for a, b in zip(cuts, cuts[1:]):
            n = max(1, int(math.ceil((b - a) / MAX - 1e-6)))
            spans += [(a + (b - a) * q / n, a + (b - a) * (q + 1) / n) for q in range(n)]
        visible = {a.id for a in self.visible_actors(T0, run[0].bi)}
        parts = []
        for x in run:
            for c in x.cands:
                if c in visible and c not in parts:
                    parts.append(c)
        for c in cues:
            if c.speaker in visible and c.speaker not in parts:
                parts.append(c.speaker)
        lines = {p: sum(1 for c in cues if c.speaker == p) for p in parts}

        def partner(x):
            others = sorted((p for p in parts if p != x), key=lambda p: -lines.get(p, 0))
            if others:
                return others[0]
            rest = [a for a in self.visible_actors(T0, run[0].bi) if a.id != x]
            return rest[0].id if rest else None

        out, prev, last, sizes, ntwo = [], [], None, {}, 0
        base_of = lambda o: "close" if o.camera == "close" else "medium"

        def single(aid, orig, role):
            """khung đơn: cỡ luân phiên theo người (lần đầu theo shot gốc, lần sau đổi cỡ)."""
            b = base_of(orig)
            alt = "medium" if b == "close" else "close"
            last_size = sizes.get(aid)
            size = b if last_size is None else (alt if last_size == b else b)
            sizes[aid] = size
            return (role, aid, size)

        for k, (a, b) in enumerate(spans):
            ov = {}
            for c in cues:
                o = min(b, c.t1) - max(a, c.t0)
                if o > 0:
                    ov[c.speaker] = ov.get(c.speaker, 0.0) + o
            spk = max(ov, key=ov.get) if ov else None
            if spk is not None and ov[spk] < min(1.0, 0.3 * (b - a)):
                spk = None
            orig = next((x for x in run if x.t0 <= (a + b) / 2 < x.t1), run[-1])
            p1 = prev[-1] if prev else None
            p2 = prev[-2] if len(prev) > 1 else None
            nxt = next((c.speaker for c in cues if c.t0 >= b - 0.35), None)
            if spk is not None:
                mate = partner(spk)
                if p1 and p1[1] == spk and p1[0] != "two":
                    # cùng người tiếp tục trong khung đơn → khung đôi (vẫn thấy người nói) hoặc đổi cỡ
                    fr = ("two", spk, "two") if mate else single(spk, orig, "spk")
                elif (mate and p1 and p2 and p1[0] != "two" and p2[0] != "two" and b - a >= 3.0
                      and sum(1 for q in prev[-3:] if q[0] == "two") == 0 and len(prev) % 3 == 2):
                    fr = ("two", spk, "two")          # thỉnh thoảng nhắc lại không gian hai người
                else:
                    fr = single(spk, orig, "spk")
                last = spk
            else:
                mate = partner(last) if last else None
                if last is None:
                    fr = ("two", nxt, "two")          # mở chuỗi bằng khung đôi
                elif mate is not None and not (p1 and p1[0] == "react"):
                    fr = single(mate, orig, "react")  # lặng sau lời: mặt người nghe
                else:
                    fr = ("two", last, "two")
            if p1 is not None and fr == p1:
                fr = ("two", fr[1], "two") if fr[0] != "two" else single(fr[1] or last, orig, "spk")
            role, aid, size = fr
            ns = copy.copy(orig)
            ns.t0, ns.t1 = a, b
            ns.sub = 0 if abs(a - orig.t0) < 1e-6 else 1
            ns.id = orig.id if ns.sub == 0 and abs(b - orig.t1) < 1e-6 else f"{orig.id}.{k + 1:02d}"
            ns.cut_in = orig.cut_in if ns.sub == 0 else "cut"
            ns.subjects, ns.hide, ns.subject = [], set(), None
            ns.force = fr
            mate = partner(aid) if aid else None
            ns.pair = [x for x in (aid, mate) if x]
            if size == "two":
                ns.move = "lock_or_reframe"
                ns.variant = ntwo
                ntwo += 1
            out.append(ns)
            prev.append(fr)
        return out

    _TL_STOP = {"Hai", "Trận", "Tên", "Năm", "Chữ", "Cận", "Ngày"}

    def _mark_timelines(self, shots):
        """nhịp trục năm: dùng tài sản engine/assets/graphics/GFX_TL_<phim>.py, preset theo đuôi mã cảnh
        (S03, S10…). Nhịp graphic khớp từ khóa/nhãn mốc → hiện suốt nhịp; nhịp thường có 'mốc/trục' và
        ≥2 năm → hiện ở shot đầu nhịp (shot đó dựng rộng để dải chữ không che mặt)."""
        fid = self.film.get("id") or str(self.sp.get("id", "")).split("-")[0]
        mod, err = load_asset("graphics", f"GFX_TL_{fid}")
        suffix = str(self.sp.get("id", "")).split("-")[-1]
        pre = (getattr(mod, "PRESETS", {}) or {}).get(suffix) if mod is not None else None
        if pre is None:
            return
        evs = list(pre.get("events") or [])
        band = (pre.get("band") or "").lower()
        beats = {}
        for s in shots:
            beats.setdefault(s.bi, []).append(s)
        for bi, group in sorted(beats.items()):
            text = group[0].beat_text or ""
            low = text.lower()
            graphic = any(s.fp == "graphic" for s in group)
            if graphic and ("bản đồ" in low or "sơ đồ" in low):
                continue
            yrs = _years(text)
            kw = any(w in low for w in ("mốc", "trục", "dòng thời gian", "thời gian"))

            def hit(ev):
                if str(ev[0]) in yrs:
                    return True
                toks = [w for w in re.findall(r"\w+", ev[1]) if w[:1].isupper() and len(w) >= 3 and w not in self._TL_STOP]
                return any(re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text) for w in toks)
            matched = [e for e in evs if hit(e)]
            band_hit = bool(band) and any(w in low for w in re.findall(r"\w+(?:\s\w+)?", band)[:1])
            eligible = (graphic and (kw or matched or band_hit)) or (kw and len(yrs) >= 2)
            if not eligible:
                continue
            kwargs = {"preset": suffix}
            if graphic and matched and len(matched) < len(evs) and not kw and not band_hit:
                kwargs = {"events": matched, "highlight": str(matched[-1][0])}
            on = group if graphic else group[:1]
            for s in on:
                s.gfx = (mod, kwargs, on[0].t0, on[-1].t1)

    def _plan(self, s, idx):
        self._plan_inner(s, idx)
        prev = self._prev_shot if idx > 0 else None
        # hai cận liền nhau cùng một người → cắt nhảy: shot sau đổi thành khung đơn trung cảnh
        if (prev is not None and s.mode == "close" and prev.mode == "close" and s.subject is not None
                and prev.subject is s.subject):
            a = s.subject
            self._frame_group(s, [a], 2.5)
            s.subject = None
        # tránh cắt nhảy: hai shot liền nhau cùng người, cùng cỡ khung → đổi khung đơn ↔ khung đôi
        if (prev is not None and s.mode == "stage" and prev.mode == "stage" and s.subjects
                and prev.subjects and not s.follow and s.cam0 and prev.cam0
                and [a.id for a in s.subjects] == [a.id for a in prev.subjects]
                and abs(s.cam0[2] / prev.cam0[2] - 1) < 0.25):
            cast = self.visible_actors(s.t0, s.bi)
            s.hide = set()
            if s.force and len(s.subjects) == 1:
                # chuỗi thoại đã chia vai: giữ người trong khung, chỉ đổi cỡ (trung → cận)
                s.mode, s.subject, s.subjects = "close", s.subjects[0], []
            elif s.force:
                self._frame_group(s, list(s.subjects), 1.6 if s.cam0[2] > 1.85 else 2.3)
            elif len(s.subjects) == 1 and len(cast) > 1:
                self._frame_group(s, cast, 2.0)
            elif len(s.subjects) >= 2:
                spk = self._active_of([a.id for a in s.subjects], s) or s.subjects[0]
                self._frame_group(s, [spk], 2.5)
        # quy tắc cắt: shot sau gần trùng khung shot trước (cùng tâm, cùng cỡ) → đổi cỡ cảnh rõ rệt
        if (prev is not None and s.mode == "stage" and prev.mode == "stage" and not s.subjects
                and not s.follow and s.cam0 is not None and prev.cam0 is not None):
            pe = self.cam_at(prev, prev.t1 - 1e-3)
            z0 = s.cam0[2]
            if (abs(s.cam0[0] - pe[0]) * z0 < 0.12 * self.W and abs(math.log(z0 / pe[2])) < 0.15
                    and abs(s.cam0[1] - pe[1]) * z0 < 0.08 * self.H):
                f = 1.3 if pe[2] < 1.7 else 0.78
                s.cam0 = (s.cam0[0], s.cam0[1], s.cam0[2] * f)
                s.cam1 = (s.cam1[0], s.cam1[1], s.cam1[2] * f)
        if s.mode == "stage" and not s.follow and s.cam0 is not None:
            self._clear_cast(s)
        self._prev_shot = s

    def _map_for(self, s):
        """tài sản bản đồ engine/assets/maps/MAP_<phim>.py (nạp lại mỗi lần gọi); chọn preset theo
        chú thích '"preset" (Pxx-Syy)' trong docstring, rồi theo chữ trùng với tựa preset."""
        fid = self.film.get("id") or str(self.sp.get("id", "")).split("-")[0]
        mid = f"MAP_{fid}"
        mod, err = load_asset("maps", mid)
        if mod is None:
            self.warn.append(f"thiếu tài sản bản đồ {mid} ({err}) — shot {s.id} dùng cảnh rộng bối cảnh")
            return None
        presets = list(getattr(mod, "META", {}).get("presets") or getattr(mod, "SPECS", {}).keys())
        sid = self.sp.get("id", "")
        pick = None
        for name, scene in re.findall(r'"(\w+)"\s*\((P\d+-S\d+)\)', mod.__doc__ or ""):
            if scene == sid and (not presets or name in presets):
                pick = name
                break
        if pick is None and presets:
            text = s.beat_text.lower()
            specs = getattr(mod, "SPECS", {})

            def score(n):
                title = str(specs.get(n, {}).get("title", n)).lower()
                return sum(1 for w in re.findall(r"\w+", title) if len(w) > 2 and w in text)
            pick = max(presets, key=score)
        return mod, pick

    def _map_anim(self, s, mod, preset):
        """kịch bản động của sơ đồ (film_map.RiverMap) cho nhịp chứa shot s, khớp lời dẫn trong nhịp."""
        key = (s.bi, preset)
        if key in self._map_anims:
            return self._map_anims[key]
        spec = (getattr(mod, "SPECS", {}) or {}).get(preset) if preset else None
        rm = None
        if isinstance(spec, dict) and spec.get("zones") and spec.get("channel"):
            same = [x for x in self.shots if x.bi == s.bi]
            bt0 = min(x.t0 for x in same)
            bt1 = max(x.t1 for x in same)
            narr = [c for c in self.cues if c.speaker not in self.actors and c.t1 > bt0 and c.t0 < bt1]
            if narr:
                c = max(narr, key=lambda c: min(c.t1, bt1) - max(c.t0, bt0))
                pieces, t0, t1 = (c.pieces or [(c.text, c.t0, c.t1)]), c.t0, c.t1
            else:
                pieces, t0, t1 = [], bt0 + 1.5, max(bt0 + 4.0, bt1 - 4.0)
            times = film_map.keyword_times(pieces, t0, t1)
            try:
                rm = film_map.RiverMap(spec, times)
            except (KeyError, IndexError, TypeError, ValueError) as e:
                self.warn.append(f"sơ đồ {preset}: không dựng được diễn tiến ({e}) — vẽ tĩnh")
                rm = None
        self._map_anims[key] = rm
        return rm

    def _map_cam(self, s, u):
        """(z, fx, fy) máy quay trên sơ đồ: rộng → đẩy vào khu cọc → rộng (khi có diễn tiến)."""
        rm = s.map_anim
        if rm is None:
            z0, fx, fy = ((1.0, 0.5, 0.5), (1.22, 0.47, 0.53), (1.15, 0.55, 0.57))[s.variant % 3]
            z = z0 * (1.0 + 0.05 * _ease(u))
            fx += s.drift * 0.015 * u
        else:
            zx, zy = rm.zone
            fxm, fym = (zx + rm.mouth[0]) / 2, (zy + rm.mouth[1]) / 2
            e = _ease(u)
            if s.map_role == "first":
                z, fx, fy = lerp(1.0, 1.22, e), lerp(0.5, lerp(0.5, zx, 0.4), e), lerp(0.5, lerp(0.5, zy, 0.4), e)
            elif s.map_role == "mid":
                # đẩy vào đến khi thuyền mắc cọc, rồi lùi chậm cho thấy lại cửa sông khi lời dẫn chú giải
                tp = clamp((rm.T["stuck1"] + 0.8 - s.t0) / s.dur, 0.4, 0.85)
                if u <= tp:
                    z = lerp(1.72, 1.95, _ease(u / tp))
                else:
                    z = lerp(1.95, 1.50, _ease((u - tp) / (1 - tp)))
                fx, fy = fxm + 0.01 * s.drift * (1 - 2 * e), fym
            elif s.map_role == "last":
                e2 = _ease(clamp(u / 0.55, 0, 1))
                z = lerp(1.35, 1.0, e2) * (1.0 + 0.02 * clamp((u - 0.55) / 0.45, 0, 1))
                fx, fy = lerp(fxm, 0.5, e2), lerp(fym, 0.5, e2)
            else:
                z, fx, fy = lerp(1.0, 1.08, e), lerp(0.5, 0.52, e), lerp(0.5, 0.52, e)
        half = 0.5 / z
        return z, clamp(fx, half, 1 - half), clamp(fy, half, 1 - half)

    def draw_map(self, ctx, s, t):
        """sơ đồ ước lệ trọn khung. Có diễn tiến (khu cọc + lòng sông): cọc, con nước, thuyền chạy theo
        lời dẫn; tựa ở shot đầu/cuối nhịp, chú thích "ước lệ" ở mọi shot (vẽ theo khung, không bị cắt)."""
        W, H = self.W, self.H
        mod, preset, t_beat = s.map
        rm = s.map_anim
        u = (t - s.t0) / s.dur
        z, fx, fy = self._map_cam(s, u)
        ctx.save()
        ctx.set_source_rgb(0.80, 0.70, 0.50); ctx.paint()
        ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-fx * W, -fy * H)
        try:
            film_map.draw_base(mod, ctx, W, H, max(0.0, t - t_beat), preset, strip_zones=rm is not None)
            if rm is not None:
                film_map.draw_overlay(ctx, W, H, t, rm)
        except Exception as e:  # noqa: BLE001 — tài sản bản đồ do tác nhân khác viết
            msg = f"tài sản bản đồ lỗi khi vẽ ({e}) — shot {s.id} dùng cảnh rộng"
            if msg not in self.warn:
                self.warn.append(msg)
            ctx.restore()
            s.mode = "stage"
            s.cam0 = s.cam1 = (W / 2, H / 2, 1.04)
            self.draw_stage(ctx, s, t, self.cam_at(s, t))
            return
        ctx.restore()
        # viền tối nhẹ như ống kính, không đổi màu giấy
        g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.72)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
        g.add_color_stop_rgba(1, 0.05, 0.03, 0.01, 0.35)
        ctx.set_source(g); ctx.paint()
        spec = (getattr(mod, "SPECS", {}) or {}).get(preset) or {}
        title_rect = None
        if s.map_role in ("first", "last", "only"):
            tw = film_map.label(ctx, W, H, spec.get("title", ""), W / 2, H * 0.105, 0.052,
                                smooth(clamp((t - s.t0 - 0.1) / 0.5, 0, 1)))
            title_rect = (W / 2 - tw / 2 - H * 0.02, H * 0.04, W / 2 + tw / 2 + H * 0.02, H * 0.125)
        if rm is not None:
            film_map.screen_labels(ctx, W, H, t, rm,
                                   lambda mx, my: ((mx - fx) * W * z + W / 2, (my - fy) * H * z + H / 2),
                                   t_beat, title_rect)
        # chú thích "ước lệ" giữ liên tục qua các shot của nhịp (chỉ hiện dần ở đầu nhịp)
        film_map.caption_strip(ctx, W, H, spec.get("note", ""), smooth(clamp((t - t_beat - 0.2) / 0.5, 0, 1)))

    def _half_w(self, o):
        x0, _, x1, _ = self.bank.extents(o, "full")
        return max(abs(x0), abs(x1)) * self._actor_stage(o)[2] / 100.0

    def _clear_cast(self, s):
        """dịch ngang máy ít nhất có thể để không ai bị mép khung cắt nửa người ở đầu/cuối shot
        (người trong khung chính phải nằm trọn). Không tìm được thì giữ nguyên."""
        W = self.W
        cast = [o for o in self.visible_actors(s.t0, s.bi) if o.id not in s.hide]
        if not cast:
            return
        subs = {id(a) for a in s.subjects}
        info = [(self._actor_stage(o)[0], self._half_w(o), id(o) in subs) for o in cast]
        m = 0.02 * W

        def ok(cam):
            cx, _, z = self.stage.clamp_cam(*cam)
            for ax, hw, must in info:
                sx, h = W / 2 + (ax - cx) * z, hw * z
                inside = sx - h >= m and sx + h <= W - m
                outside = sx + h <= -m or sx - h >= W + m
                if (must and not inside) or not (inside or outside):
                    return False
            return True

        c0, c1 = s.cam0, s.cam1
        for step in range(0, 61):
            for sgn in ((1,) if step == 0 else (1, -1)):
                dx = sgn * step * 0.01 * W
                a, b = (c0[0] + dx, c0[1], c0[2]), (c1[0] + dx, c1[1], c1[2])
                if ok(a) and ok(b):
                    s.cam0, s.cam1 = a, b
                    return

    def _plan_inner(self, s, idx):
        W, H, st = self.W, self.H, self.stage
        if s.gfx and s.fp != "graphic":
            # shot mang trục năm: khung rộng, người nhỏ ở nửa dưới, dải chữ ở nửa trên
            s.drift = 1 if idx % 2 == 0 else -1
            s.mode = "stage"
            c = (W / 2 + s.drift * 0.02 * W, H * 0.5, 1.04)
            s.cam0, s.cam1 = c, (c[0] - s.drift * 0.015 * W, c[1], 1.07)
            return
        cast = [a for a in self.visible_actors(s.t0, s.bi)]
        cast_ids = [a.id for a in cast]
        cands = [c for c in s.cands if c in self.actors]
        text = s.beat_text.lower()
        props = props_for(s.beat_text)
        if len(props) > 1 and "water" in props:
            props = [p for p in props if p != "water"]
        shot_cues = [self.cue_by_id[c] for c in s.cue_ids if c in self.cue_by_id]
        speaking = [c for c in self.cues if c.t1 > s.t0 and c.t0 < s.t1 and c.speaker in self.actors]
        # hướng trôi máy luân phiên giữa các shot liền nhau (tránh hai khung giống hệt nhau)
        s.drift = (1 if idx % 2 == 0 else -1) * (1 if self.seed % 2 else -1)
        wants_insert = (s.fp == "detail" or s.pp == "detail" or text.startswith("cận") or text.startswith("cắt sang")) \
            and props and not speaking
        # thẻ tên khi nhịp là "Tên …"/"Màn tên …"
        named = self._mentions(s.beat_text, list(self.actors.keys()))
        if re.search(r"(^|\s)(màn\s+)?tên\b", text) and named and s.si == 0 and s.sub == 0:
            a = self.actors[named[0]]
            s.title = (s.t0 + 0.8, min(6.5, s.dur - 1.0), a.name + (f" · {a.role}" if a.role else ""))
        yrs = _years(s.beat_text)
        beat_t0 = (s.beat or {}).get("start_ms", s.t0 * 1000.0) / 1000.0
        if s.gfx:
            pass
        elif s.fp == "graphic" and (len(yrs) >= 3 or (len(yrs) >= 2 and ("trục" in text or "thời gian" in text))):
            s.timeline = (beat_t0, yrs)
        elif s.fp == "graphic" and yrs and s.si == 0:
            s.caption = (s.t0 + 0.8, min(7.0, s.dur - 1.0), " · ".join(f"Năm {y}" if i == 0 else y for i, y in enumerate(yrs)))
        if s.fp == "graphic" and ("bản đồ" in text or "sơ đồ" in text):
            m = self._map_for(s)
            if m is not None:
                s.mode, s.map, s.variant = "map", (m[0], m[1], beat_t0), s.si % 3
                nb = len((s.beat or {}).get("shots") or []) or 1
                s.map_role = "only" if nb == 1 else ("first" if s.si == 0 else ("last" if s.si >= nb - 1 else "mid"))
                s.map_anim = self._map_anim(s, m[0], m[1])
                return

        if s.fp == "graphic":
            s.mode = "stage"
            c = (W / 2 + s.drift * 0.02 * W, H * 0.5, 1.04)
            s.cam0, s.cam1 = c, (c[0] - s.drift * (0.0 if s.move == "lock" else 0.015 * W), c[1], 1.06 if s.move != "lock" else 1.04)
            if cast and s.si > 0 and not s.gfx and not s.timeline:
                self._frame_group(s, cast, 1.4)
            return
        if s.force:
            role, aid, size = s.force
            a = self.actors.get(aid) if aid else None
            if size == "close" and a is not None:
                s.mode, s.subject = "close", a
                return
            if size == "two" or a is None:
                grp = [self.actors[x] for x in s.pair if x in self.actors and x in cast_ids]
                if len(grp) < 2:
                    grp = cast
                if grp:
                    self._frame_group(s, grp, 2.2 if s.variant % 2 == 0 else 1.7)
                else:
                    self._frame_poi(s, idx, z=1.6)
                return
            self._frame_group(s, [a], 2.5)
            return
        if s.camera == "close":
            if cands:
                sub = self._active_of(cands, s) or self.actors[cands[0]]
                s.mode, s.subject = "close", sub
            elif cast and wants_insert and s.si % 3 == 2:
                # nhịp cận dài nhiều shot: xen một cận người (phản ứng) để không lặp đạo cụ
                sub = self._active_of(cast_ids, s) or cast[(s.si // 3) % len(cast)]
                s.mode, s.subject = "close", sub
            elif wants_insert or (s.pp == "detail" and props):
                s.mode, s.prop = "insert", props[(s.si) % len(props)] if props else ("water" if st.water else "scroll")
                s.variant = s.si % 3
            elif cast:
                sub = self._active_of(cast_ids, s) or cast[s.si % len(cast)]
                s.mode, s.subject = "close", sub
            elif props:
                s.mode, s.prop = "insert", props[s.si % len(props)]
            else:
                s.mode = "stage"
                self._frame_poi(s, idx, z=2.0)
            return
        if s.camera == "high":
            s.mode = "stage"
            s.cam0 = (W / 2 - s.drift * 0.03 * W, H * 0.62, 1.22)
            s.cam1 = (W / 2 + s.drift * 0.03 * W, H * 0.66, 1.26)
            return
        # wide / medium
        if s.move == "smooth_follow" or (s.fp == "action" and "thuyền" in text and not cast):
            if self.ambient.boats:
                b = max(self.ambient.boats, key=lambda bb: bb["s"])
                s.mode, s.follow = "stage", True
                s.anchor = (b, (s.t0 + s.t1) / 2, W * 0.5)
                zm = (2.2 if b["s"] < 0.8 else 1.7) if s.camera == "medium" else 1.35
                z = 1 + (zm - 1) / Stage.DEPTH["mid"]
                s.cam0 = s.cam1 = (W / 2, b["y"], z)
                return
        if s.camera == "wide":
            s.mode = "stage"
            if s.fp == "space" or s.move == "slow_reframe":
                s.cam0 = (W / 2 - s.drift * 0.10 * W, H / 2, 1.0)
                s.cam1 = (W / 2 + s.drift * 0.10 * W, H / 2, 1.05)
            else:
                cx = W / 2
                if cast:
                    cx = lerp(W / 2, sum(a.x for a in cast) / len(cast) * W, 0.5)
                s.cam0 = (cx - s.drift * 0.02 * W, H / 2, 1.03)
                s.cam1 = (cx + s.drift * 0.02 * W, H / 2, 1.06)
            return
        # medium
        if cands:
            group = [self.actors[c] for c in cands]
            s.subjects = group
            k = (idx + s.si) % 3
            if len(group) >= 2 and k:
                # thoại: xen khung đôi với khung đơn người đang nói / người nghe (shot–phản shot)
                spk = self._active_of(cands, s) or group[0]
                if k == 2 and s.dur <= 9.0:
                    # khung phản ứng ngắn của người nghe
                    spk = next((g for g in group if g is not spk), spk)
                self._frame_group(s, [spk], 2.5)
            else:
                self._frame_group(s, group, 2.2 if len(group) > 1 else 2.6)
            return
        if wants_insert and props and s.si % 2 == 1:
            s.mode, s.prop = "insert", props[(s.si // 2) % len(props)]
            return
        if cast:
            k = idx % 4
            if k == 0 or len(cast) == 1 and k == 2:
                self._frame_group(s, cast, 1.9 if len(cast) > 1 else 2.3)
            elif k == 1:
                self._frame_group(s, [cast[s.si % len(cast)]], 2.6)
            elif k == 2:
                self._frame_poi(s, idx, z=1.6)
            else:
                self._frame_group(s, [cast[(s.si + 1) % len(cast)]], 2.6)
            if "nhìn" in text and "xa" in text:
                s.look_far = True
                if len(s.subjects) == 1 and s.cam0:
                    # nhìn ra xa (quay lưng người kia): khoảng nhìn đổi phía theo hướng mặt mới
                    ax = self._actor_stage(s.subjects[0])[0]
                    s.cam0 = (2 * ax - s.cam0[0], s.cam0[1], s.cam0[2])
                    s.cam1 = (2 * ax - s.cam1[0], s.cam1[1], s.cam1[2])
            return
        self._frame_poi(s, idx, z=1.7)

    def _active_of(self, ids, s):
        best, bt = None, 0.0
        for c in self.cues:
            if c.speaker in ids:
                ov = min(c.t1, s.t1) - max(c.t0, s.t0)
                if ov > bt:
                    best, bt = self.actors.get(c.speaker), ov
        return best

    def _actor_stage(self, a):
        y = self.stage.floor - a.depth * 0.05 * self.H
        h = self.char_h * (1 - 0.16 * a.depth) * a.height
        return a.x * self.W, y, h

    def _frame_group(self, s, group, z):
        W, H = self.W, self.H
        xs = [self._actor_stage(a)[0] for a in group]
        tops = []
        for a in group:
            x, y, h = self._actor_stage(a)
            y0 = self.bank.extents(a, "full")[1]
            tops.append(y + y0 * h / 100.0)
        top = min(tops)
        if len(group) == 1:
            a = group[0]
            cx, z, group = self._clear_single(s, a, z)
        else:
            cx = (min(xs) + max(xs)) / 2
            span = max(xs) - min(xs) + 0.30 * W
            z = min(z, W / span * 1.0)
        z = max(1.15, z)
        cy = top + 0.44 * H / z
        s.mode = "stage"
        s.subjects = group
        if s.move == "lock_or_slow_push":
            s.cam0, s.cam1 = (cx, cy, z * 0.96), (cx, cy + 0.004 * H, z * 1.04)
        elif s.move in ("lock_or_slow_reframe", "slow_reframe"):
            s.cam0, s.cam1 = (cx - s.drift * 0.025 * W / z, cy, z), (cx + s.drift * 0.025 * W / z, cy, z * 1.02)
        else:
            s.cam0, s.cam1 = (cx - s.drift * 0.006 * W / z, cy, z), (cx + s.drift * 0.006 * W / z, cy, z * 1.008)

    def _clear_single(self, s, a, z):
        """khung đơn: người đứng cạnh nằm trọn trong khung hoặc ra hẳn ngoài. Thử tăng nhẹ zoom và
        bớt khoảng nhìn; không được thì 'cheat' như phim hoạt hình: không vẽ người bị mép khung cắt
        trong shot này (nhân vật nói với người ngoài khung, khoảng nhìn hướng về phía người đó)."""
        W = self.W
        ax = self._actor_stage(a)[0]
        others = [o for o in self.visible_actors(s.t0, s.bi) if o is not a]
        m = 0.03 * W

        def partial(cx, zz, slack=0.0):
            out = []
            for o in others:
                sx = W / 2 + (self._actor_stage(o)[0] - cx) * zz
                hw = self._half_w(o) * zz
                inside = sx - hw >= m and sx + hw <= W - m
                outside = sx + hw <= -m - slack or sx - hw >= W + m + slack
                if not (inside or outside):
                    out.append(o.id)
            return out

        for zz in (z, z * 1.12, z * 1.25):
            for lr in (0.16, 0.10, 0.04, 0.0):
                cx = ax + a.facing * lr * W / zz
                if not partial(cx, zz):
                    return cx, zz, [a]
        cx = ax + a.facing * 0.13 * W / z
        # chừa biên cho chuyển động máy trong shot
        s.hide = set(partial(cx, z, slack=0.06 * W))
        return cx, z, [a]

    def _frame_poi(self, s, idx, z):
        """khung phong cảnh không người: thuyền dân / chân trời / cò / mặt đất, bố cục 1/3."""
        W, H, st, amb = self.W, self.H, self.stage, self.ambient
        text = s.beat_text.lower()
        comps = []
        if amb.boats:
            comps.append("boat")
        comps.append("horizon")
        if amb.egrets:
            comps.append("egret")
        comps.append("ground")
        if "thuyền" in text and amb.boats:
            c = "boat"
        elif any(w in text for w in ("chân trời", "núi", "thành", "trời")):
            c = "horizon"
        elif "nước" in text and amb.egrets and idx % 2:
            c = "egret"
        else:
            c = comps[idx % len(comps)]
        d = Stage.DEPTH["mid"]
        tm = (s.t0 + s.t1) / 2

        def cam_for(px, py, zm):
            zz = 1 + (zm - 1) / d
            return W / 2 + (px - W / 2) / d, H / 2 + (py - H / 2) / d, clamp(zz, 1.12, 2.7)

        s.mode = "stage"
        s.comp = c
        if c == "boat":
            b = amb.boats[idx % len(amb.boats)]
            dirn = 1 if b["v"] > 0 else -1
            xm = W * (0.5 + 0.12 * s.drift)
            s.anchor = (b, tm, xm)
            zm = 1.55 if b["s"] < 0.8 else 1.3
            p0 = cam_for(xm + dirn * 0.04 * W, b["y"] - 0.05 * H, zm)
            s.cam0, s.cam1 = p0, (p0[0] + dirn * 0.02 * W, p0[1], p0[2] * 1.03)
        elif c == "horizon":
            zm = 1.22
            hz = amb.hz
            py = hz + (0.5 - 0.36) * H / zm
            px = W * (0.5 - 0.16 * s.drift)
            p0 = cam_for(px, py, zm)
            s.cam0, s.cam1 = p0, (p0[0] + s.drift * 0.05 * W, p0[1], p0[2] * 1.02)
        elif c == "egret":
            e = amb.egrets[idx % len(amb.egrets)]
            zm = 1.9
            p0 = cam_for(e["x"] + e["face"] * 0.07 * W, e["y"] - 0.06 * H, zm)
            s.cam0, s.cam1 = p0, (p0[0], p0[1], p0[2] * 1.05)
        else:
            cx = W * (0.5 + 0.12 * s.drift)
            s.cam0 = (cx, H * 0.60, 1.35)
            s.cam1 = (cx - s.drift * 0.03 * W, H * 0.61, 1.42)

    # ------------------------------------------------ camera theo thời gian
    def cam_at(self, s, t):
        W, H = self.W, self.H
        u = (t - s.t0) / s.dur
        e = _ease(u) if s.move != "lock" else 0.0
        if s.move in ("lock_or_reframe",) and not s.follow:
            e = 0.5 * u
        if s.follow and self.ambient.boats:
            b = s.anchor[0] if s.anchor else self.ambient.boats[0]
            bx, by = self.ambient.boat_pos(b, t)
            d = Stage.DEPTH["mid"]
            z = s.cam0[2] * (1 + 0.03 * u)
            # dẫn trước thuyền một chút theo hướng đi
            lead = (1 if b["v"] > 0 else -1) * 0.08 * W / z
            cx = W / 2 + (bx + lead - W / 2) / d
            cy = H / 2 + (by - 0.03 * H - H / 2) / d
            return self.stage.clamp_cam(cx, cy, z)
        cx = lerp(s.cam0[0], s.cam1[0], e)
        cy = lerp(s.cam0[1], s.cam1[1], e)
        z = lerp(s.cam0[2], s.cam1[2], e)
        # đối thoại: dịch nhẹ về người đang nói (reframe), làm mượt 1 s
        if len(s.subjects) >= 2 and s.move in ("lock_or_reframe", "lock_or_slow_push"):
            off = 0.0
            for c in self.cues:
                if c.speaker in [a.id for a in s.subjects] and c.t0 < s.t1 and c.t1 > s.t0:
                    a = self.actors[c.speaker]
                    dx = (a.x * W - cx) * 0.18
                    off += dx * (smooth(clamp((t - c.t0 + 0.3) / 1.2, 0, 1)) - smooth(clamp((t - c.t1 - 0.6) / 1.2, 0, 1)))
            cx += off
        return self.stage.clamp_cam(cx, cy, z)

    def shot_at(self, t):
        for s in self.shots:
            if s.t0 <= t < s.t1:
                return s
        return self.shots[-1] if t >= self.shots[-1].t1 else self.shots[0]

    # ------------------------------------------------ diễn xuất từng khung
    def perf(self, a, t, others, glance=True, look_far=False):
        """(anim, ph, expr, mouth, lean_deg, breath, facing)"""
        cue = a.cue_at(t)
        mouth = cue.mouth(t) if cue else "X"
        expr = "neutral"
        energy = 0.0
        if cue:
            expr = cue.expr
            energy = cue.energy(t)
        else:
            # người nghe: biểu cảm theo câu của người đang nói (dịu hơn)
            for o in others:
                oc = o.cue_at(t)
                if oc and oc.expr in ("sad", "smile", "fear"):
                    expr = oc.expr if oc.expr != "fear" else "sad"
                    break
        if a.group and cue:
            expr = "shout"
        facing = a.facing
        speaker_now = [o for o in others if o.speaking(t)]
        if speaker_now and not a.speaking(t):
            sp = speaker_now[0]
            facing = 1 if sp.x > a.x else -1
        elif look_far and not a.speaking(t) and not a.group:
            facing = -facing
        elif glance and not a.speaking(t) and not a.group:
            # lời dẫn kể (không ai nói): thỉnh thoảng quay nhìn ra xa
            per = 13.0 + 5.0 * a.phase
            u = ((t + a.phase * 17.0) % per) / per
            if 0.55 < u < 0.80:
                facing = -facing
        breath = 1.0 + 0.008 * math.sin(math.tau * (t / 3.7 + a.phase))
        sway = 0.45 * math.sin(math.tau * (t / 6.1 + a.phase * 2))
        lean = sway
        if cue:
            # nhấn theo âm tiết: nghiêng về phía người nghe, gật ở dấu câu
            lean += facing * (0.6 + 1.0 * energy)
            for bt in cue.beats:
                dt = t - bt
                if -0.1 < dt < 0.5:
                    lean += 1.6 * math.sin(math.pi * clamp((dt + 0.1) / 0.6, 0, 1))
        else:
            # người nghe gật nhẹ sau câu của người nói
            for o in speaker_now:
                oc = o.cue_at(t)
                if oc:
                    for bt in oc.beats:
                        dt = t - bt - 0.25
                        if 0 < dt < 0.6:
                            lean += 1.1 * math.sin(math.pi * dt / 0.6)
        return "idle", 0.0, expr, mouth, lean, breath, facing

    # ------------------------------------------------ vẽ
    def _draw_opts(self, a):
        """trong nhà / cảnh đời thường: xin tài sản bản cất vũ khí (draw(..., armed=False)) nếu tài sản có vũ khí."""
        if self.stage.interior and a.armed_asset:
            return {"armed": False}
        return None

    def draw_actor_full(self, ctx, a, cam, t, others, glance=True, look_far=False):
        st = self.stage
        x, y, h = self._actor_stage(a)
        sx, sy, z = st.project(cam, x, y, 1.0)
        k = h / (100.0 * a.height) * a.height * z / 1.0
        k = (h / 100.0) * z
        if sx < -0.6 * self.W or sx > 1.6 * self.W:
            return
        anim, ph, expr, mouth, lean, breath, facing = self.perf(a, t, others, glance, look_far)
        spr, ox, oy, kr = self.bank.get(a, "full", anim, ph, expr, mouth, k, facing < 0, self._draw_opts(a))
        dk = k / kr
        # bóng tiếp đất
        L = self.light
        ctx.save()
        ctx.translate(sx - L.side * 0.08 * h * z, sy)
        ctx.scale(1.0, 0.16)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 0.22 * h * z)
        g.add_color_stop_rgba(0, 0.03, 0.02, 0.04, 0.42 * (1 - 0.5 * L.overcast))
        g.add_color_stop_rgba(1, 0.03, 0.02, 0.04, 0.0)
        ctx.arc(0, 0, 0.22 * h * z, 0, math.tau); ctx.set_source(g); ctx.fill()
        ctx.restore()
        ctx.save()
        ctx.translate(sx, sy)
        ctx.rotate(math.radians(lean))
        ctx.scale(dk * (2.0 - breath) ** 0.3, dk * breath)
        ctx.set_source_surface(spr, -ox, -oy)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint()
        ctx.restore()

    def draw_stage(self, ctx, s, t, cam, out_scale=1.0, with_actors=True):
        st = self.stage
        names = st.layers
        order = [n for n in ("sky", "far", "mid", "near") if n in names]
        for n in order:
            st.draw_layers(ctx, cam, t, [n], out_scale)
            if out_scale == 1.0:
                if n == "sky":
                    self.ambient.draw_sky(ctx, cam, t)
                elif n == "far":
                    self.ambient.draw_far(ctx, cam, t)
                    self._haze(ctx, cam, Stage.DEPTH["far"], 1.0)
                elif n == "mid":
                    self.ambient.draw_mid(ctx, cam, t)
                    self._haze(ctx, cam, Stage.DEPTH["mid"], 0.4)
        if with_actors:
            # người bị "cheat" ra ngoài khung vẫn tính cho hướng nhìn/nghe, chỉ không vẽ
            allacts = sorted(self.visible_actors(t, s.bi) + self.troop, key=lambda a: -a.depth)
            ids = {a.id for a in allacts}
            talk = any(c.speaker in ids and c.t1 > s.t0 and c.t0 < s.t1 for c in self.cues)
            for a in allacts:
                if a.id in s.hide:
                    continue
                self.draw_actor_full(ctx, a, cam, t, [o for o in allacts if o is not a],
                                     glance=not talk and len(s.subjects) != 1, look_far=s.look_far)

    def _haze(self, ctx, cam, d, k):
        """phối cảnh không khí: phủ sương nhạt quanh đường chân trời lên các lớp xa."""
        if self.stage.interior:
            return
        L, H, W = self.light, self.H, self.W
        a = (0.10 + 0.22 * L.overcast + (0.10 if L.mist else 0.0)) * k
        if a < 0.01:
            return
        hz = self.ambient.hz
        y = self.stage.project(cam, 0, hz, d)[1]
        zd = self.stage.plane(cam, d)[2]
        col = {"night": (0.10, 0.14, 0.26), "dusk": mix(L.key, (0.75, 0.62, 0.66), 0.5)}.get(L.tod, mix(L.key, (0.84, 0.88, 0.93), 0.65))
        g = cairo.LinearGradient(0, y - 0.45 * H * zd, 0, y + 0.18 * H * zd)
        g.add_color_stop_rgba(0, *col, a * 0.25)
        g.add_color_stop_rgba(0.72, *col, a)
        g.add_color_stop_rgba(1, *col, 0.0)
        ctx.rectangle(0, 0, W, H)
        ctx.set_source(g)
        ctx.fill()

    def _dof_backdrop(self, ctx, s, t, cam):
        """nền mờ (độ sâu trường ảnh nông) cho cận: dựng 1/3 rồi phóng lên."""
        W, H = self.W, self.H
        sc = 1.0 / 3.0
        w, h = int(W * sc) + 1, int(H * sc) + 1
        if self._dof is None or self._dof.get_width() != w:
            self._dof = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(self._dof)
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        # draw_layers đã tự quy đổi điểm ảnh của mặt nhỏ qua out_scale (không scale ngữ cảnh lần nữa)
        self.stage.draw_layers(c, cam, t, [n for n in ("sky", "far", "mid", "near") if n in self.stage.layers], sc)
        self._dof.flush()
        _box_blur(self._dof, 1)
        ctx.save()
        ctx.scale(1 / sc, 1 / sc)
        ctx.set_source_surface(self._dof, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint()
        ctx.restore()
        # mờ thêm bằng lớp không khí
        ctx.set_source_rgba(*mix(self.light.amb, (0.85, 0.87, 0.9), 0.5), 0.10)
        ctx.paint()

    def draw_close(self, ctx, s, t):
        W, H = self.W, self.H
        a = s.subject
        x, y, h = self._actor_stage(a)
        u = (t - s.t0) / s.dur
        push = 1.0 + (0.06 * _ease(u) if s.move in ("lock_or_slow_push", "lock_or_slow_reframe") else 0.015 * u)
        # nền cận: máy rộng hơn (≤1,55×) để lau/sông/trời còn nhận ra được, chỉ mờ nhẹ
        bcam = self.stage.clamp_cam(x + a.facing * 0.10 * W, y - h * 0.80, 1.55 * push)
        self._dof_backdrop(ctx, s, t, bcam)
        others = [o for o in self.visible_actors(t, s.bi) if o is not a]
        anim, ph, expr, mouth, lean, breath, _ = self.perf(a, t, others)
        facing = a.facing            # cận: giữ hướng nhìn cố định suốt shot (không lật giữa chừng)
        x0, y0, x1, y1 = self.bank.extents(a, "bust")
        k = max(0.0055 * H, 0.92 * H / max(1.0, (y1 - y0))) * push
        spr, ox, oy, kr = self.bank.get(a, "bust", "idle", 0.0, expr, mouth, k, facing < 0, self._draw_opts(a))
        dk = k / kr
        sx = W * (0.40 if facing > 0 else 0.60) + (W * 0.010 * math.sin(t * 0.23 + a.phase * 5))
        sy = max(0.10 * H - y0 * k, 1.02 * H - y1 * k) + H * 0.006 * math.sin(t * 0.31 + a.phase * 3)
        hb = 0.0
        ctx.save()
        ctx.translate(sx, sy + hb)
        ctx.rotate(math.radians(lean * 0.8))
        ctx.scale(dk, dk * breath)
        ctx.set_source_surface(spr, -ox, -oy)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint()
        ctx.restore()

    def draw_insert(self, ctx, s, t):
        W, H = self.W, self.H
        u = (t - s.t0) / s.dur
        st = self.stage
        bx = W * (0.5 + 0.2 * s.drift)
        by = st.water[0] if st.water else H * 0.6
        bcam = st.clamp_cam(bx, by, 1.7)
        self._dof_backdrop(ctx, s, t, bcam)
        ctx.set_source_rgba(0.02, 0.02, 0.04, 0.12); ctx.paint()
        if s.prop not in ("water", "stakes", "reeds"):
            self._insert_surface(ctx, s.drift)
        # biến thể: 0 = toàn đạo cụ đẩy chậm; 1 = cận hơn, lệch phía kia, trượt ngang
        if s.variant == 1:
            sc = 1.32 + 0.04 * _ease(u)
            cx = W * (0.5 + 0.10 * s.drift) - s.drift * W * 0.03 * u
            cy = H * 0.66
        else:
            sc = 1.0 + 0.05 * _ease(u)
            cx = W * (0.5 - 0.04 * s.drift) + s.drift * W * 0.02 * u
            cy = H * 0.60
        if s.prop in ("water", "stakes", "reeds"):
            cy = H * 0.58
        draw_prop(ctx, s.prop, W, H, t, self.light, cx=cx, cy=cy, scale=sc, stage=st, text=s.beat_text)

    def _insert_surface(self, ctx, drift):
        """mặt phẳng đặt đạo cụ: sàn gỗ (nội cảnh), bờ đất ẩm (sông), đất nện (nơi khác)."""
        W, H, L, st = self.W, self.H, self.light, self.stage
        y0 = H * 0.44
        if st.interior:
            base = (0.40, 0.25, 0.14)
        elif st.water:
            base = (0.40, 0.33, 0.24)
        else:
            base = (0.46, 0.38, 0.27)
        lit = mix(base, L.key, 0.30)
        dark = mix(base, (0.03, 0.02, 0.03), 0.45)
        g = cairo.LinearGradient(0 if L.side < 0 else W, 0, W if L.side < 0 else 0, 0)
        g.add_color_stop_rgb(0, *lit); g.add_color_stop_rgb(1, *dark)
        ctx.save()
        ctx.push_group()
        ctx.rectangle(0, y0, W, H - y0)
        ctx.set_source(g)
        ctx.fill()
        # vân ván gỗ / vệt đất theo phối cảnh
        rng = random.Random(77)
        vx = W * (0.5 + 0.1 * drift)
        n = 14 if st.interior else 22
        for i in range(n):
            xb = (i + 0.5) / n * W * 1.8 - 0.4 * W
            ctx.move_to(vx + (xb - vx) * 0.25, y0)
            ctx.line_to(xb, H)
            ctx.set_line_width(H * (0.003 if st.interior else 0.0015) * (0.6 + rng.random()))
            ctx.set_source_rgba(0.05, 0.03, 0.02, 0.28 if st.interior else 0.10)
            ctx.stroke()
        # mép xa mờ hòa vào nền
        g = cairo.LinearGradient(0, y0 - H * 0.02, 0, y0 + H * 0.10)
        fog = mix(L.amb, (0.85, 0.86, 0.88), 0.4)
        g.add_color_stop_rgba(0, *fog, 0.0)
        g.add_color_stop_rgba(0.25, *fog, 0.35)
        g.add_color_stop_rgba(1, *fog, 0.0)
        ctx.rectangle(0, y0 - H * 0.02, W, H * 0.12)
        ctx.set_source(g)
        ctx.fill()
        # tối dần về phía máy
        g = cairo.LinearGradient(0, H * 0.75, 0, H)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
        g.add_color_stop_rgba(1, 0.02, 0.01, 0.02, 0.35)
        ctx.rectangle(0, H * 0.75, W, H * 0.25)
        ctx.set_source(g)
        ctx.fill()
        ctx.pop_group_to_source()
        m = cairo.LinearGradient(0, y0, 0, y0 + H * 0.09)
        m.add_color_stop_rgba(0, 0, 0, 0, 0.0)
        m.add_color_stop_rgba(1, 0, 0, 0, 1.0)
        ctx.mask(m)
        ctx.restore()

    def frame(self, t, surf=None):
        W, H = self.W, self.H
        if surf is None:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        s = self.shot_at(t)
        if s.id not in self.shots_rendered:
            self.shots_rendered.append(s.id)
        self._draw_shot(ctx, s, t)
        # hòa tan khi shot được đánh dấu dissolve_candidate
        if s.cut_in == "dissolve_candidate" and t - s.t0 < 0.6:
            i = self.shots.index(s)
            if i > 0:
                prev = self.shots[i - 1]
                tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
                self._draw_shot(cairo.Context(tmp), prev, t)
                ctx.set_source_surface(tmp, 0, 0)
                ctx.paint_with_alpha(1.0 - smooth((t - s.t0) / 0.6))
        self._draw_text(ctx, s, t)
        surf.flush()
        return surf

    def _draw_shot(self, ctx, s, t):
        self._use(s.stage_key or self.main_key)
        self.ambient.anchor = s.anchor
        # cò ở mặt phẳng giữa dễ trông như đứng cạnh chân nhân vật khi cận người → ẩn trong shot người
        self.ambient.show_egrets = not s.subjects and not s.follow   # máy bám thuyền: cò dễ bị mép dưới cắt
        if s.mode == "close" and s.subject is not None:
            self.draw_close(ctx, s, t)
        elif s.mode == "insert":
            self.draw_insert(ctx, s, t)
        elif s.mode == "map":
            self.draw_map(ctx, s, t)
            return
        else:
            cam = self.cam_at(s, t)
            self.draw_stage(ctx, s, t, cam)
            self.ambient.draw_front(ctx, cam, t)
        self.grade.apply(ctx, t, 1.0)

    def _draw_text(self, ctx, s, t):
        W, H = self.W, self.H

        def alpha(t0, dur, fade=0.7):
            if t < t0 or t > t0 + dur:
                return 0.0
            return min(1.0, (t - t0) / fade, (t0 + dur - t) / fade)

        if self.title_card:
            t0, dur, txt, sub = self.title_card
            hud.title_card(ctx, W, H, txt, sub, alpha(t0, dur))
        place_on = False
        for (t0, dur, txt) in self.place_captions:
            a = alpha(t0, dur)
            if a > 0:
                hud.caption(ctx, W, H, txt, a)
                place_on = True
        if s.title and not place_on:
            t0, dur, txt = s.title
            hud.caption(ctx, W, H, txt, alpha(t0, dur))
        elif s.caption and not place_on:
            t0, dur, txt = s.caption
            hud.caption(ctx, W, H, txt, alpha(t0, dur))
        if s.gfx:
            mod, kw, g0, g1 = s.gfx
            try:
                mod.draw(ctx, W, H, max(0.0, t - g0), a=alpha(g0 + 0.2, g1 - g0 - 0.2), **kw)
            except Exception as e:  # noqa: BLE001 — tài sản đồ họa do tác nhân khác viết
                msg = f"tài sản trục năm lỗi ({e}) — bỏ trục năm ở shot {s.id}"
                if msg not in self.warn:
                    self.warn.append(msg)
        if s.timeline and s.mode != "map":
            t_beat, yrs = s.timeline
            end = max(sh.t1 for sh in self.shots if sh.timeline == s.timeline)
            timeline(ctx, W, H, yrs, t - t_beat, alpha(t_beat + 0.3, end - t_beat - 0.3))
        # nhãn hư cấu: cảnh tái dựng hoặc đang có lời thoại hư cấu
        fa = 1.0 if self.fiction_scene else 0.0
        for (a0, a1) in self.fiction_windows:
            if a0 - 0.4 <= t <= a1 + 0.4:
                fa = max(fa, min(1.0, (t - a0 + 0.4) / 0.4, (a1 + 0.4 - t) / 0.4))
        if fa > 0:
            fiction_tag(ctx, W, H, FICTION_TEXT, fa)


# ---------------------------------------------------------------- API
def render_scene(film_plan, scene_plan, literary_scene, out_mp4, *, res=(1280, 720), fps=24,
                 start_ms=None, end_ms=None, cue_timing=None, stills=None):
    t_begin = time.time()
    if scene_plan.get("battle_ref") or "beats" not in scene_plan:
        raise ValueError(f"{scene_plan.get('id')} là cảnh trận (battle_ref) — dựng bằng engine.render, không bằng film_scene")
    W, H = int(res[0]), int(res[1])
    s0, s1 = int(scene_plan["start_ms"]), int(scene_plan["end_ms"])
    r0 = s0 if start_ms is None else int(clamp(int(start_ms), s0, s1))
    r1 = s1 if end_ms is None else int(clamp(int(end_ms), s0, s1))
    if r1 <= r0:
        raise ValueError(f"khoảng dựng rỗng: {r0}–{r1} ms (cảnh {s0}–{s1})")
    warnings = []
    sc = SceneRenderer(film_plan, scene_plan, literary_scene, W, H, fps, cue_timing, warnings)
    n = max(1, int(round((r1 - r0) * fps / 1000.0)))
    result = {"scene": scene_plan.get("id"), "start_ms": r0, "end_ms": r1, "warnings": warnings,
              "renderer_version": RENDERER_VERSION}
    if stills:
        paths = []
        if str(out_mp4).lower().endswith(".mp4"):
            base = os.path.splitext(out_mp4)[0] + "_t"
            os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
        else:
            os.makedirs(out_mp4, exist_ok=True)
            base = os.path.join(out_mp4, f"{scene_plan.get('id', 'scene')}_t")
        tt = time.time()
        for sec in stills:
            t = r0 / 1000.0 + clamp(float(sec), 0.0, (r1 - r0) / 1000.0 - 1.0 / fps)
            surf = sc.frame(t)
            p = f"{base}{t - s0 / 1000.0:06.1f}.png"
            surf.write_to_png(p)
            paths.append(p)
        result.update(duration_s=0.0, frames=len(paths), stills=paths, out=None,
                      ms_per_frame=round((time.time() - tt) * 1000 / max(1, len(paths)), 1))
    else:
        os.makedirs(os.path.dirname(os.path.abspath(out_mp4)) or ".", exist_ok=True)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
               "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_mp4]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        tt = time.time()
        try:
            for i in range(n):
                t = r0 / 1000.0 + i / float(fps)
                c = cairo.Context(surf)
                c.set_operator(cairo.OPERATOR_CLEAR); c.paint()
                sc.frame(t, surf)
                proc.stdin.write(surf.get_data())
        finally:
            proc.stdin.close()
            rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg lỗi (mã {rc}) khi ghi {out_mp4}")
        result.update(duration_s=round(n / float(fps), 4), frames=n, out=out_mp4, stills=[],
                      ms_per_frame=round((time.time() - tt) * 1000 / n, 1))
    result["shots_rendered"] = list(sc.shots_rendered)
    result["elapsed_s"] = round(time.time() - t_begin, 2)
    # bỏ cảnh báo trùng
    seen, uniq = set(), []
    for w in warnings:
        if w not in seen:
            seen.add(w); uniq.append(w)
    result["warnings"] = uniq
    return result


def load_film(film_id):
    with open(os.path.join(ROOT, "screenplay", "director", "films", f"{film_id}.json"), encoding="utf-8") as f:
        plan = json.load(f)
    with open(os.path.join(ROOT, "screenplay", "films", f"{film_id}.json"), encoding="utf-8") as f:
        lit = json.load(f)
    return plan, lit


def find_scene(plan, lit, scene_id):
    sp = next((s for s in plan.get("scenes", []) if s.get("id") == scene_id), None)
    ls = next((s for s in lit.get("scenes", []) if s.get("id") == scene_id), None)
    if sp is None:
        raise KeyError(f"không có cảnh {scene_id} trong kế hoạch đạo diễn")
    return sp, ls or {}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Dựng một cảnh phim không phải trận ra MP4/PNG.")
    ap.add_argument("film")
    ap.add_argument("scene")
    ap.add_argument("--out", default="out/scene_tests/")
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--start-ms", type=int, default=None)
    ap.add_argument("--end-ms", type=int, default=None)
    ap.add_argument("--stills", default=None, help="giây tính từ đầu đoạn dựng, ví dụ 5,20")
    ap.add_argument("--cue-timing", default=None, help="file JSON {cue_id: [start_s, end_s]} (giây tuyệt đối)")
    a = ap.parse_args(argv)
    W, H = (int(v) for v in a.res.lower().split("x"))
    plan, lit = load_film(a.film)
    sp, ls = find_scene(plan, lit, a.scene)
    cue_timing = None
    if a.cue_timing:
        with open(a.cue_timing, encoding="utf-8") as f:
            cue_timing = json.load(f)
    stills = [float(x) for x in a.stills.split(",")] if a.stills else None
    out = a.out
    if not stills and not out.lower().endswith(".mp4"):
        os.makedirs(out, exist_ok=True)
        out = os.path.join(out, f"{a.scene}.mp4")
    res = render_scene(plan, sp, ls, out, res=(W, H), fps=a.fps, start_ms=a.start_ms, end_ms=a.end_ms,
                       cue_timing=cue_timing, stills=stills)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
