# -*- coding: utf-8 -*-
"""Diễn viên cho cảnh phim không phải trận — dùng bởi engine/film_scene.py.

- Nạp nhân vật NV từ engine/assets/characters/<NV>.py (nạp lại khi file đổi); thiếu thì vẽ
  hình người trung tính bằng rig (draw_human, đồ dân K28 hoặc kit của nhân vật) + miệng phủ.
- Khẩu hình tiếng Việt: mỗi âm tiết → hình miệng theo nguyên âm chính (a/ă/â→A, e/ê→E, i/y→I,
  o/ô/ơ→O, u/ư→U), phụ âm đầu m/b/p→X (khép), ph/v→F; ngắt ở dấu câu. Miệng chỉ động trong
  cửa sổ thoại của chính nhân vật (cue_timing thật nếu có).
- Biểu cảm theo nghĩa câu (buồn/quyết/giận/sợ/vui), người nghe gật nhẹ, thở, đung đưa, nghiêng
  về người đối thoại; quay đầu nhìn xa khi lời dẫn kể.
- Kho sprite có khóa (id, view, anim, pha, biểu cảm, miệng, bậc raster, lật, ánh sáng); ánh sáng
  (màu môi trường, khóa/bóng theo phía, viền sáng) nướng một lần vào sprite.
"""
import inspect
import math
import zlib
import re
import unicodedata
from collections import OrderedDict

import cairo

from .core import clamp, smooth, mix, hex2rgb
from .film_stage import load_asset, load_data

# ---------------------------------------------------------------- khẩu hình
_TONES = {"\u0300", "\u0301", "\u0303", "\u0309", "\u0323"}
_WORD = re.compile(r"[^\W\d_]+|[,.;:!?…]+", re.UNICODE)


def _base(word):
    """bỏ dấu thanh, giữ dấu mũ/móc/trăng."""
    nfd = unicodedata.normalize("NFD", word.lower())
    return unicodedata.normalize("NFC", "".join(ch for ch in nfd if ch not in _TONES))


_VOWEL = {"a": "A", "ă": "A", "â": "A", "e": "E", "ê": "E", "i": "I", "y": "I",
          "o": "O", "ô": "O", "ơ": "O", "u": "U", "ư": "U"}


def syllable_viseme(word):
    """(hình miệng mở đầu hoặc None, hình miệng nguyên âm) cho một âm tiết tiếng Việt."""
    w = _base(word)
    if not w:
        return None, "X"
    onset = None
    if w.startswith("ph") or w.startswith("v"):
        onset = "F"
    elif w[0] in "mbp":
        onset = "X"
    i = 0
    if w.startswith("qu"):
        i = 2
    elif w.startswith("gi") and len(w) > 2 and w[2] in _VOWEL:
        i = 2
    while i < len(w) and w[i] not in _VOWEL:
        i += 1
    if i >= len(w):
        return onset, "E"
    v = w[i]
    nxt = w[i + 1] if i + 1 < len(w) else ""
    # âm đệm o/u trước nguyên âm chính: oa, oe, uy, uê, ua(sau q)…
    if v in "ou" and nxt in _VOWEL and (nxt in "aăeêy" or (v == "u" and nxt in "yê")):
        v = nxt
    return onset, _VOWEL.get(v, "E")


def mouth_track(text, t0, t1):
    """Danh sách (a, b, mouth) phủ [t0, t1] theo âm tiết của câu; ngoài các đoạn là 'X'."""
    toks = _WORD.findall(text or "")
    items = []
    for tk in toks:
        if tk[0] in ",.;:!?…":
            items.append(("pause", 1.8 if any(c in tk for c in ".!?…") else 1.1))
        else:
            items.append(("syl", 1.0, tk))
    if not items or t1 <= t0:
        return []
    while items and items[-1][0] == "pause":
        items.pop()
    tot = sum(it[1] for it in items) or 1.0
    span = max(0.05, (t1 - t0) - 0.12)
    k = span / tot
    out = []
    t = t0 + 0.04
    for it in items:
        d = it[1] * k
        if it[0] == "syl":
            onset, vis = syllable_viseme(it[2])
            a = t
            if onset:
                out.append((a, a + d * 0.22, onset))
                a += d * 0.22
            out.append((a, t + d * 0.84, vis))
            out.append((t + d * 0.84, t + d, "E" if vis in "AO" else "X"))
        else:
            out.append((t, t + d, "X"))
        t += d
    return out


_SAD = ("mất", "chết", "đau", "buồn", "tiếc", "khóc", "thương", "tang", "nhớ", "đã làm việc")
_FIRM = ("giặc", "đánh", "quyết", "phải", "giữ", "thề", "không lùi", "chặn")
_FEAR = ("sợ", "lo ", "hãi", "nguy")
_JOY = ("vui", "mừng", "cười", "mong", "hy vọng", "về nhà", "bình yên", "dễ hiểu")


def sentiment(text):
    s = (text or "").lower()
    if any(w in s for w in _FEAR):
        return "fear"
    if any(w in s for w in _FIRM):
        return "determined"
    if any(w in s for w in _SAD):
        return "sad"
    if any(w in s for w in _JOY):
        return "smile"
    if s.count("!") >= 2:
        return "shout"
    return "neutral"


# ---------------------------------------------------------------- diễn viên
class Cue:
    def __init__(self, cid, speaker, t0, t1, text, pieces=None):
        self.id, self.speaker, self.t0, self.t1, self.text = cid, speaker, t0, t1, text or ""
        self.fiction = False
        # pieces: [(câu, t0, t1)] — mốc từng đoạn TTS thật (voice_manifest); miệng khép giữa các đoạn
        self.pieces = [(str(x), float(a), float(b)) for x, a, b in (pieces or []) if b > a]
        if self.pieces:
            self.track = [m for (x, a, b) in self.pieces for m in mouth_track(x, a, b)]
        else:
            self.track = mouth_track(self.text, t0, t1)
        self.expr = sentiment(self.text)
        # nhịp gật: sau dấu câu
        self.beats = [b for (a, b, m) in self.track if m == "X" and b - a > 0.12]

    def mouth(self, t):
        if t < self.t0 or t > self.t1 or not self.track:
            return "X"
        lo, hi = 0, len(self.track) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            a, b, m = self.track[mid]
            if t < a:
                hi = mid - 1
            elif t >= b:
                lo = mid + 1
            else:
                return m
        return "X"

    def energy(self, t):
        if t < self.t0 - 0.2 or t > self.t1 + 0.4:
            return 0.0
        return smooth(clamp((t - self.t0 + 0.2) / 0.4, 0, 1)) * (1 - smooth(clamp((t - self.t1) / 0.4, 0, 1)))


class Actor:
    def __init__(self, nid, kit_id=None, group=False, warnings=None, order=0, unit="civilian"):
        chars = load_data("characters")
        kits = load_data("kits")
        info = chars.get(nid, {})
        self.id = nid
        self.name = info.get("ten", nid)
        self.role = info.get("vai_tro", "")
        self.kit_id = kit_id or info.get("kit") or "K28"
        self.kit = dict(kits.get(self.kit_id) or kits.get("K28") or {})
        self.group = group
        self.unit = unit
        self.order = order
        self.x = 0.5          # vị trí ngang theo bề rộng khung (sân khấu)
        self.facing = 1       # +1 nhìn phải, -1 nhìn trái
        self.depth = 0.0      # 0 = hàng trước; >0 lùi sâu (nhỏ hơn, cao hơn)
        self.cues = []
        self.phase = (zlib.crc32(str(nid).encode("utf-8")) % 997) / 997.0
        self.mod = None
        self.missing = False
        if not group:
            self.mod, err = load_asset("characters", nid)
            if err == "missing":
                self.missing = True
                if warnings is not None:
                    warnings.append(f"thiếu tài sản nhân vật {nid} ({self.name}); dùng hình người trung tính")
            elif err and warnings is not None:
                warnings.append(f"nhân vật {nid}: {err}")
        self.height = float(getattr(self.mod, "META", {}).get("height", 1.0) or 1.0) if self.mod else 1.0

    def refresh(self):
        if not self.group:
            mod, err = load_asset("characters", self.id)
            if mod is not None:
                self.mod = mod

    @property
    def armed_asset(self):
        """tài sản có vẽ vũ khí (gọi _weapon) — để cảnh nội thất/đời thường xin bản cất vũ khí."""
        mod = self.mod
        if mod is None:
            return False
        hit = getattr(self, "_armed", None)
        if hit is None or hit[0] != id(mod):
            try:
                src = inspect.getsource(mod)
            except (OSError, TypeError):
                src = ""
            hit = (id(mod), "_weapon(" in src)
            self._armed = hit
        return hit[1]

    def cue_at(self, t):
        for c in self.cues:
            if c.t0 - 0.2 <= t <= c.t1 + 0.4:
                return c
        return None

    def speaking(self, t):
        return any(c.t0 <= t <= c.t1 for c in self.cues)


# ---------------------------------------------------------------- kho sprite
class SpriteBank:
    def __init__(self, light, budget_mb=420):
        self.light = light
        self.cache = OrderedDict()
        self.bytes = 0
        self.budget = budget_mb * 1024 * 1024
        self.bbox = {}
        self.errors = set()
        self.warn = None
        self._noopt = set()

    def accepted(self, actor, opts):
        """phần của opts (vd {"armed": False}) mà hàm draw của tài sản nhận; thiếu thì cảnh báo một lần."""
        if not opts or actor.mod is None:
            return {}
        try:
            ps = inspect.signature(actor.mod.draw).parameters
        except (TypeError, ValueError):
            return {}
        if any(p.kind == p.VAR_KEYWORD for p in ps.values()):
            return dict(opts)
        out = {k: v for k, v in opts.items() if k in ps}
        for k in opts:
            if k not in ps and (actor.id, k) not in self._noopt:
                self._noopt.add((actor.id, k))
                if self.warn is not None:
                    self.warn.append(f"tài sản nhân vật {actor.id} chưa có tham số draw(..., {k}=…) — vẽ mặc định")
        return out

    # -- vẽ thô (đơn vị tài sản)
    def _draw_raw(self, ctx, actor, view, anim, ph, expr, mouth, opts=None):
        mod = actor.mod
        if mod is not None and (actor.id, view) not in self.errors:
            try:
                ctx.save()
                mod.draw(ctx, actor.kit, anim, ph, view=view, expr=expr, mouth=mouth, **(opts or {}))
                ctx.restore()
                return
            except TypeError:
                ctx.restore()
                try:
                    ctx.save()
                    if view == "bust":
                        raise TypeError("không có view bust")
                    mod.draw(ctx, actor.kit, anim, ph)
                    ctx.restore()
                    return
                except Exception as e:  # noqa: BLE001
                    ctx.restore()
                    self._err(actor, view, e)
            except Exception as e:  # noqa: BLE001
                ctx.restore()
                self._err(actor, view, e)
        _fallback_figure(ctx, actor, view, anim, ph, expr, mouth)

    def _err(self, actor, view, e):
        self.errors.add((actor.id, view))
        if self.warn is not None:
            self.warn.append(f"nhân vật {actor.id} view={view} lỗi khi vẽ ({e}); dùng hình trung tính")

    def extents(self, actor, view):
        key = (actor.id, view, id(actor.mod))
        if key not in self.bbox:
            rec = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
            c = cairo.Context(rec)
            self._draw_raw(c, actor, view, "idle", 0.0, "shout", "A")
            x, y, w, h = rec.ink_extents()
            if w <= 0 or h <= 0:
                x, y, w, h = (-40, -110, 80, 112) if view == "full" else (-45, -75, 90, 110)
            pad = 0.06 * max(w, h)
            self.bbox[key] = (x - pad, y - pad, x + w + pad, y + h + pad)
        return self.bbox[key]

    def get(self, actor, view, anim, ph, expr, mouth, k_screen, flip, opts=None):
        """Trả (surface, ox, oy, k_raster): ox,oy = gốc tài sản trong sprite (px).
        opts: tham số thêm cho draw của tài sản (vd armed=False trong nhà), chỉ gửi khi tài sản nhận."""
        q = math.ceil(math.log2(max(k_screen, 0.05)) * 4) / 4.0
        k = 2.0 ** q
        opts = self.accepted(actor, opts)
        key = (actor.id, id(actor.mod), view, anim, round(ph, 3), expr, mouth, q, flip, self.light.key_id(),
               tuple(sorted(opts.items())))
        hit = self.cache.get(key)
        if hit is not None:
            self.cache.move_to_end(key)
            return hit
        x0, y0, x1, y1 = self.extents(actor, view)
        w, h = int((x1 - x0) * k) + 4, int((y1 - y0) * k) + 4
        w, h = max(2, min(w, 4096)), max(2, min(h, 4096))
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(surf)
        c.set_antialias(cairo.ANTIALIAS_GOOD)
        if flip:
            c.translate(w, 0); c.scale(-1, 1)
        c.translate(2 - x0 * k, 2 - y0 * k)
        c.scale(k, k)
        self._draw_raw(c, actor, view, anim, ph, expr, mouth, opts)
        surf.flush()
        _bake_light(surf, self.light, view)
        ox = (w - (2 - x0 * k)) if flip else (2 - x0 * k)
        val = (surf, ox, 2 - y0 * k, k)
        self.cache[key] = val
        self.bytes += surf.get_stride() * h
        while self.bytes > self.budget and len(self.cache) > 1:
            _, old = self.cache.popitem(last=False)
            self.bytes -= old[0].get_stride() * old[0].get_height()
        return val


def _bake_light(surf, L, view):
    """màu môi trường + khóa/bóng theo phía nguồn sáng + viền sáng, nướng vào sprite."""
    w, h = surf.get_width(), surf.get_height()
    c = cairo.Context(surf)
    c.set_operator(cairo.OPERATOR_ATOP)
    c.set_source_rgba(*L.amb, L.amb_a)
    c.paint()
    x_l = 0 if L.side < 0 else w
    g = cairo.LinearGradient(x_l, 0, w - x_l, 0)
    g.add_color_stop_rgba(0.0, *L.key, L.key_a)
    g.add_color_stop_rgba(0.45, *L.key, 0.0)
    g.add_color_stop_rgba(0.55, 0.06, 0.05, 0.12, 0.0)
    g.add_color_stop_rgba(1.0, 0.06, 0.05, 0.12, L.shadow_a)
    c.set_source(g); c.paint()
    if view == "full":
        g = cairo.LinearGradient(0, h * 0.62, 0, h)
        g.add_color_stop_rgba(0, 0.05, 0.04, 0.08, 0.0)
        g.add_color_stop_rgba(1, 0.05, 0.04, 0.08, 0.22)
        c.set_source(g); c.paint()
    if L.rim_a > 0.02:
        d = max(1.0, 0.0045 * h)
        dx, dy = L.side * d, -0.6 * d
        rim = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        r = cairo.Context(rim)
        r.set_source_rgba(*mix(L.key, (1, 1, 1), 0.15), 1.0)
        r.mask_surface(surf, 0, 0)
        r.set_operator(cairo.OPERATOR_DEST_OUT)
        r.set_source_surface(surf, -dx, -dy)
        r.paint()
        rim.flush()
        c.set_operator(cairo.OPERATOR_ATOP)
        c.set_source_surface(rim, 0, 0)
        c.paint_with_alpha(clamp(0.55 * L.rim_a, 0, 1))
    surf.flush()


# ---------------------------------------------------------------- hình trung tính (thiếu tài sản)
def _fallback_figure(ctx, actor, view, anim, ph, expr, mouth):
    from .rig import draw_human, _circle, OUTLINE
    ctx.save()
    if view == "bust":
        ctx.scale(1.9, 1.9)
        ctx.translate(0, 68)
        ctx.rectangle(-60, -140, 120, 112)
        ctx.clip()
    a = anim if anim in ("idle", "walk", "run") else "idle"
    draw_human(ctx, actor.kit, getattr(actor, "unit", "civilian"), a, ph, 1.0)
    # miệng phủ lên mặt (đầu rig: tâm ~ (0,-92), mặt quay phải)
    shapes = {"A": (3.2, 2.6), "E": (3.4, 1.4), "I": (3.0, 0.9), "O": (2.0, 2.4), "U": (1.4, 1.6), "F": (2.8, 0.8)}
    mx, my = 5.6, -87.5
    if mouth in shapes:
        rx, ry = shapes[mouth]
        ctx.save(); ctx.translate(mx, my); ctx.scale(rx / 2, ry / 2); ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
        ctx.set_source_rgb(0.28, 0.06, 0.05); ctx.fill()
    else:
        bend = {"smile": -0.8, "sad": 0.7}.get(expr, 0.0)
        ctx.move_to(mx - 1.6, my + bend * 0.5); ctx.curve_to(mx - 0.5, my - bend * 0.4, mx + 0.5, my - bend * 0.4, mx + 1.6, my + bend * 0.5)
        ctx.set_line_width(0.8); ctx.set_source_rgb(0.30, 0.10, 0.08); ctx.stroke()
    ctx.restore()
