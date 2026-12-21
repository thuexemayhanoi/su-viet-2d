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

# disarm-1 (21/12, báo cáo P14): tài sản vẽ vũ khí cầm tay qua hàm riêng (_glaive, _sword, _spear…) mà draw()
# chưa nhận armed= thì cảnh trong nhà/đời thường không cất được vũ khí (Lê Hoàn chĩa trường đao về Dương Vân Nga
# và vua nhỏ trong điện). Nay SpriteBank tạm thay các hàm vũ khí cầm tay đó bằng hàm rỗng khi cảnh xin armed=False;
# giữ nỏ (vật cốt truyện P01), gươm đeo hông, cung đeo lưng, khiên.
DISARM_VERSION = "disarm-1"
# người cưỡi ngựa: tài sản vẽ theo cỡ riêng, đầu người cưỡi 150–200 đơn vị (người đứng 100), ngựa lưng ngang đầu
# người đứng → tướng cưỡi cao 1,5–1,9 lần lính đứng cạnh (21/12, #41 P25 T39 bến Thiên Mạc). Thu từng tài sản sao cho
# đỉnh đầu người cưỡi (bỏ cán giáo, cờ rời) ở MOUNT_HEAD đơn vị (~1,3–1,4 người đứng), không phóng to, không dưới
# MOUNT_MIN. Dùng cho cảnh thường (film_scene, Actor.height) và cảnh trận (sprites). mount-1 (hệ số chung 0,72) làm
# người cưỡi thấp ngang lính đứng ở NV096 → bỏ, không phát hành.
MOUNT_VERSION = "mount-2"
MOUNT_HEAD = 140.0
MOUNT_MIN = 0.66


def _mount_probe(mod, kit, _cache={}):
    """(cưỡi?, hệ số thu) của tài sản nhân vật, tính một lần: toàn thân là người cưỡi ngựa/voi khi khối thân rộng
    > 80 đơn vị ở tầm 50–105 trên đất ít nhất 10 hàng (cùng luật SpriteBank.is_mounted); sinh vật (META creature)
    không tính. Đỉnh người cưỡi: mặt nạ mở 9×9 (bỏ cán giáo/cột cờ mảnh), lấy mảng lớn nhất (người + ngựa)."""
    if mod is None:
        return False, 1.0
    key = id(mod)
    if key not in _cache:
        meta = getattr(mod, "META", None) or {}
        res = (False, 1.0)
        if not meta.get("creature"):
            import numpy as np
            surf = cairo.ImageSurface(cairo.FORMAT_A8, 500, 400)
            ctx = cairo.Context(surf)
            ctx.translate(250, 330)
            try:
                mod.draw(ctx, kit or {}, "idle", 0.0, view="full")
                surf.flush()
                a = np.ndarray((400, surf.get_stride()), np.uint8, surf.get_data())[:, :500] > 20
                band = a[330 - 105:330 - 50]
                rows = 0
                for r in band:
                    d = np.diff(np.concatenate(([0], r.astype(np.int8), [0])))
                    st, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
                    rows += bool(len(st)) and int((en - st).max()) > 80
                if rows >= 10:
                    from scipy import ndimage as ndi
                    e = ndi.binary_opening(a, structure=np.ones((9, 9), bool))
                    lab, n = ndi.label(e)
                    top = None
                    if n:
                        sizes = ndi.sum(e, lab, range(1, n + 1))
                        ys = np.nonzero(lab == 1 + int(np.argmax(sizes)))[0]
                        top = 330 - int(ys.min())
                    k = 1.0 if not top else clamp(MOUNT_HEAD / top, MOUNT_MIN, 1.0)
                    res = (True, round(k, 3))
            except Exception:
                res = (False, 1.0)
        _cache[key] = res
    return _cache[key]


def asset_is_mounted(mod, kit=None):
    return _mount_probe(mod, kit)[0]


def mount_scale(mod, kit=None):
    """hệ số thu toàn thân của tài sản người cưỡi (1.0 nếu không cưỡi)."""
    return _mount_probe(mod, kit)[1]
_HELD_WEAPON = re.compile(r"^_(sword|swords|saber|sabre|blade|dao|glaive|spear|halberd|kich|axe|riu|mace|club|pike|kiem|guom|giao)$")
_DISARM_KEY = "__disarm__"


def _noop(*_a, **_k):
    return None


def held_weapon_helpers(mod):
    """tên các hàm vẽ vũ khí cầm tay của mô-đun tài sản (không tính nỏ, gươm đeo hông, cung đeo lưng, khiên)."""
    if mod is None or not DISARM_VERSION:
        return ()
    return tuple(sorted(n for n, v in vars(mod).items() if callable(v) and _HELD_WEAPON.match(n)))


def stub_disarm(mod):
    """True khi tài sản chỉ cất được vũ khí bằng cách thay hàm vũ khí (draw không nhận armed=)."""
    if mod is None or not DISARM_VERSION:
        return False
    try:
        ps = inspect.signature(mod.draw).parameters
    except (TypeError, ValueError, AttributeError):
        return False
    if "armed" in ps or any(p.kind == p.VAR_KEYWORD for p in ps.values()):
        return False
    return bool(held_weapon_helpers(mod))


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
    def __init__(self, nid, kit_id=None, group=False, warnings=None, order=0, unit="civilian",
                 asset_id=None, name=None):
        """asset_id: tài sản vẽ khác mã vai (vai hư cấu dùng QC01); name: tên hiển thị của vai hư cấu."""
        chars = load_data("characters")
        kits = load_data("kits")
        info = chars.get(nid, {})
        self.id = nid
        self.asset_id = asset_id or nid
        self.name = name or info.get("ten", nid)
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
        # vai hư cấu / quần chúng: tham số draw cố định (vd unit, variant của QC01) và dáng (nữ, già, trẻ)
        self.base_opts = {}
        self.look = {}
        # tài sản toàn thân là người cưỡi ngựa/voi mà cảnh không cưỡi → vẽ người đứng theo kit (giữ bản cận)
        self.standin = False
        if not group or asset_id:
            self.mod, err = load_asset("characters", self.asset_id)
            if err == "missing":
                self.missing = True
                if warnings is not None:
                    warnings.append(f"thiếu tài sản nhân vật {self.asset_id} ({self.name}); dùng hình người trung tính")
            elif err and warnings is not None:
                warnings.append(f"nhân vật {self.asset_id}: {err}")
        meta = (getattr(self.mod, "META", None) or {}) if self.mod else {}
        # tài sản trẻ em tự nhân META height khi vẽ (ctx.scale) → khai "self_scaled": sân khấu không nhân lần hai
        # (21/12, P14-S02: Đinh Toàn 0,62 bị nhân hai lần, cao ~0,38 Thái hậu như búp bê)
        self.stature = float(meta.get("height", 1.0) or 1.0)     # tầm vóc thật (so người lớn), cho logic/kiểm thử
        self.height = 1.0 if meta.get("self_scaled") else self.stature

    def refresh(self):
        if self.mod is not None:
            mod, err = load_asset("characters", self.asset_id)
            if mod is not None:
                self.mod = mod

    def look_key(self):
        return (tuple(sorted(self.base_opts.items())), tuple(sorted(self.look.items())), self.standin)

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
            hit = (id(mod), "_weapon(" in src or "_ARMED" in src      # _ARMED: tài sản vẽ qua rig.draw_human
                   or stub_disarm(mod))                              # disarm-1: hàm vũ khí cầm tay riêng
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
        if opts.get("armed") is False and "armed" not in ps and stub_disarm(actor.mod):
            out[_DISARM_KEY] = True          # disarm-1: _draw_asset thay hàm vũ khí cầm tay bằng hàm rỗng
        for k in opts:
            if k == "armed" and out.get(_DISARM_KEY):
                continue
            if k not in ps and (actor.id, k) not in self._noopt:
                self._noopt.add((actor.id, k))
                if self.warn is not None:
                    self.warn.append(f"tài sản nhân vật {actor.id} chưa có tham số draw(..., {k}=…) — vẽ mặc định")
        return out

    def opts_for(self, actor, opts=None):
        """tham số draw thực gửi cho tài sản: tham số cố định của vai + tham số của lần gọi, chỉ phần tài sản nhận."""
        merged = dict(actor.base_opts)
        merged.update(opts or {})
        return self.accepted(actor, merged)

    # -- vẽ thô (đơn vị tài sản)
    def _draw_raw(self, ctx, actor, view, anim, ph, expr, mouth, opts=None):
        if view == "full" and actor.standin:
            _fallback_figure(ctx, actor, view, anim, ph, expr, mouth)
            return
        self._draw_asset(ctx, actor, view, anim, ph, expr, mouth, opts)
        if actor.look:
            _draw_look(ctx, actor, view, anim, ph)

    def _draw_asset(self, ctx, actor, view, anim, ph, expr, mouth, opts=None):
        mod = actor.mod
        opts = dict(opts or {})
        stubs = {}
        if opts.pop(_DISARM_KEY, False) and mod is not None:
            for n in held_weapon_helpers(mod):
                stubs[n] = getattr(mod, n)
                setattr(mod, n, _noop)
        try:
            self._draw_asset_inner(ctx, actor, view, anim, ph, expr, mouth, opts)
        finally:
            for n, f in stubs.items():
                setattr(mod, n, f)

    def _draw_asset_inner(self, ctx, actor, view, anim, ph, expr, mouth, opts):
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
        key = (actor.id, view, id(actor.mod), actor.look_key())
        if key not in self.bbox:
            rec = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
            c = cairo.Context(rec)
            self._draw_raw(c, actor, view, "idle", 0.0, "shout", "A", self.opts_for(actor))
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
        opts = self.opts_for(actor, opts)
        key = (actor.id, id(actor.mod), view, anim, round(ph, 3), expr, mouth, q, flip, self.light.key_id(),
               tuple(sorted(opts.items())), actor.look_key())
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


    # -- đo dáng (đơn vị tài sản), lưu theo tài sản + dáng
    def _mask(self, actor, view, x0, y0, x1, y1, raw=False):
        w, h = int(x1 - x0), int(y1 - y0)
        s = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
        c = cairo.Context(s)
        c.translate(-x0, -y0)
        if raw:
            self._draw_asset(c, actor, view, "idle", 0.0, "neutral", "X", self.opts_for(actor))
        else:
            self._draw_raw(c, actor, view, "idle", 0.0, "neutral", "X", self.opts_for(actor))
        s.flush()
        stride = s.get_stride()
        data = bytes(s.get_data())
        return [[data[r * stride + i] > 128 for i in range(w)] for r in range(h)]

    @staticmethod
    def _runs(row):
        best = cur = 0
        for v in row:
            cur = cur + 1 if v else 0
            if cur > best:
                best = cur
        return best

    def is_mounted(self, actor):
        """toàn thân của tài sản là người cưỡi ngựa/voi (khối thân rộng > 80 đơn vị ở tầm 50–105 trên đất)."""
        if actor.mod is None:
            return False
        # sinh vật truyền thuyết (rùa vàng Kim Quy NV006) không phải người cưỡi: không bao giờ vẽ thế bằng người đứng
        # (21/12: P01-S03 rùa bị thay bằng người đứng theo kit)
        if (getattr(actor.mod, "META", None) or {}).get("creature"):
            return False
        key = ("mounted", actor.id, id(actor.mod))
        if key not in self.bbox:
            rows = self._mask(actor, "full", -200, -105, 200, -50, raw=True)
            self.bbox[key] = sum(1 for r in rows if self._runs(r) > 80) >= 10
        return self.bbox[key]

    def head_top(self, actor):
        """đỉnh đầu (kể cả mũ) trong toàn thân, đơn vị tài sản (âm, gốc ở chân): dò cột giữa, bỏ cán
        giáo/cờ mảnh; kẹp trong [-160, -80]."""
        mounted = bool(getattr(actor, "mounted", False))
        key = ("head", actor.id, id(actor.mod), actor.look_key(), mounted)
        if key not in self.bbox:
            y0 = -220
            rows = self._mask(actor, "full", -22, y0, 22, -40)
            top = None
            run = 0
            for i, r in enumerate(rows):
                if self._runs(r) >= 9:
                    run += 1
                    if run >= 6:
                        top = y0 + i - 5
                        break
                else:
                    run = 0
            ext = self.extents(actor, "full")[1]
            if top is None:
                top = ext
            # kẹp dưới −50 (trước là −80): tài sản trẻ con tự vẽ thấp (NV062 Đinh Toàn cao 62 đơn vị) bị coi như
            # cao 80 → máy ngắm trên đầu, đầu tụt xuống đáy khung (21/12, P14-S02 ~200 s)
            # người cưỡi ngựa (mount_scale): đầu cao tới ~200 đơn vị tài sản; kẹp −160 làm máy ngắm thấp hơn đầu
            self.bbox[key] = clamp(max(top, ext), -210.0 if mounted else -160.0, -50.0)
        return self.bbox[key]

    def bust_eye(self, actor):
        """tầm mắt của khung cận (view bust, gốc giữa ngực): cổ = hàng hẹp nhất trong [-58, -10], mắt ≈ cổ − 22."""
        key = ("eye", actor.id, id(actor.mod), actor.look_key())
        meta_eye = (getattr(actor.mod, "META", {}) or {}).get("bust_eye") if actor.mod is not None else None
        if key not in self.bbox and meta_eye is not None:
            # tài sản tự khai tầm mắt khung cận khi dò cổ sai (21/12, P32: NV101 đầu to vẽ thấp, quai nón làm cổ rộng)
            self.bbox[key] = float(meta_eye)
        if key not in self.bbox:
            rows = self._mask(actor, "bust", -70, -58, 70, -10)
            counts = [sum(r) for r in rows]
            if counts and max(counts) > 0:
                i = min(range(len(counts)), key=lambda j: (counts[j] if counts[j] > 0 else 999, j))
                eye = -58 + i - 22
            else:
                eye = -66
            self.bbox[key] = clamp(eye, -82.0, -40.0)
        return self.bbox[key]


def _draw_look(ctx, actor, view, anim, ph):
    """dáng vai hư cấu vẽ chồng lên QC01: nữ (khăn vấn, tóc dài sau gáy, váy), già (tóc bạc), khăn quấn
    đầu (người đàn ông thứ hai)."""
    from . import rig
    lk = actor.look
    if view == "bust":
        hx, hy, R = 0.0, -66.0, 22.0
    else:
        a = anim if anim in ("idle", "walk", "run") else "idle"
        unit = actor.base_opts.get("unit", "spear")
        p = rig.pose(a, ph % 1.0, rig.UNIT_TYPES.get(unit, rig.UNIT_TYPES["spear"])[2])
        hip = (0, -50 - p["bob"])
        sh = rig._pt(hip, 180 + p["lean"], 30)
        hx, hy = rig._pt(sh, 180 + p["lean"], 12)
        R = 9.5
    elder = lk.get("elder")
    hair = (0.70, 0.69, 0.66) if elder else (0.07, 0.05, 0.05)
    ink = (0.10, 0.07, 0.05)
    lw = max(0.6, R * 0.06)
    # đội nón/mũ theo kit: khăn vấn, khăn quấn, búi tóc nằm dưới mũ, không vẽ đè lên (21/12, báo cáo P24)
    covered = ((getattr(actor, "kit", None) or {}).get("mu") or "none") != "none"
    ctx.save()
    if lk.get("female"):
        # tóc dài buông sau gáy: vẽ phía sau hình đã có (DEST_OVER)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_DEST_OVER)
        ctx.move_to(hx - 0.95 * R, hy - 0.35 * R)
        ctx.curve_to(hx - 1.25 * R, hy + 0.6 * R, hx - 1.15 * R, hy + 1.6 * R, hx - 0.95 * R, hy + 2.3 * R)
        ctx.line_to(hx - 0.30 * R, hy + 2.1 * R)
        ctx.curve_to(hx - 0.45 * R, hy + 1.2 * R, hx - 0.35 * R, hy + 0.4 * R, hx - 0.2 * R, hy - 0.4 * R)
        ctx.close_path()
        ctx.set_source_rgb(*hair)
        ctx.fill()
        ctx.restore()
        if not covered:                  # có nón: khăn vấn khuất dưới nón → bỏ khăn, giữ váy
            # khăn vấn quanh đỉnh đầu
            scarf = (0.32, 0.27, 0.22) if elder else (0.16, 0.10, 0.09)
            ctx.new_path()
            ctx.save()
            ctx.translate(hx - 0.05 * R, hy - 0.42 * R)
            ctx.scale(1.12 * R, 0.62 * R)
            ctx.arc(0, 0, 1, math.pi * 1.02, math.pi * 1.98)
            ctx.restore()
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_width(0.46 * R)
            ctx.set_source_rgb(*ink)
            ctx.stroke_preserve()
            ctx.set_line_width(0.36 * R)
            ctx.set_source_rgb(*scarf)
            ctx.stroke()
            # đường quấn khăn
            ctx.move_to(hx - 0.85 * R, hy - 0.55 * R)
            ctx.curve_to(hx - 0.3 * R, hy - 1.05 * R, hx + 0.4 * R, hy - 1.0 * R, hx + 0.9 * R, hy - 0.62 * R)
            ctx.set_line_width(max(0.5, 0.06 * R))
            ctx.set_source_rgba(*mix(scarf, (1, 1, 1), 0.25), 0.8)
            ctx.stroke()
        if view == "full":
            # váy dài
            skirt = (0.15, 0.12, 0.12)
            ctx.move_to(-9.5, -50)
            ctx.line_to(9.5, -50)
            ctx.line_to(13.5, -3.5)
            ctx.line_to(-13.5, -3.5)
            ctx.close_path()
            ctx.set_source_rgb(*skirt)
            ctx.fill_preserve()
            ctx.set_line_width(1.2)
            ctx.set_source_rgb(*ink)
            ctx.stroke()
            ctx.move_to(-11.5, -24)
            ctx.line_to(11.5, -24)
            ctx.set_line_width(0.8)
            ctx.set_source_rgba(0.35, 0.28, 0.24, 0.8)
            ctx.stroke()
    elif lk.get("khan") and not covered:
        # khăn quấn đầu (đàn ông thường dân): dải chàm quanh đỉnh đầu, chừa búi tóc
        scarf = (0.17, 0.20, 0.30)
        ctx.new_path()
        ctx.save()
        ctx.translate(hx - 0.02 * R, hy - 0.50 * R)
        ctx.scale(1.08 * R, 0.55 * R)
        ctx.arc(0, 0, 1, math.pi * 1.05, math.pi * 1.95)
        ctx.restore()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(0.40 * R)
        ctx.set_source_rgb(*ink)
        ctx.stroke_preserve()
        ctx.set_line_width(0.30 * R)
        ctx.set_source_rgb(*scarf)
        ctx.stroke()
        ctx.move_to(hx - 0.8 * R, hy - 0.62 * R)
        ctx.curve_to(hx - 0.3 * R, hy - 1.0 * R, hx + 0.4 * R, hy - 0.98 * R, hx + 0.85 * R, hy - 0.66 * R)
        ctx.set_line_width(max(0.5, 0.05 * R))
        ctx.set_source_rgba(*mix(scarf, (1, 1, 1), 0.3), 0.8)
        ctx.stroke()
    elif elder and not covered:
        # búi tóc bạc
        ctx.arc(hx - 0.35 * R, hy - 1.08 * R, 0.38 * R, 0, math.tau)
        ctx.set_source_rgb(*hair)
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*ink)
        ctx.stroke()
        ctx.move_to(hx - 0.95 * R, hy - 0.1 * R)
        ctx.curve_to(hx - 0.9 * R, hy - 0.75 * R, hx - 0.3 * R, hy - 1.0 * R, hx + 0.3 * R, hy - 0.9 * R)
        ctx.set_line_width(0.22 * R)
        ctx.set_source_rgb(*hair)
        ctx.stroke()
    ctx.restore()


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
    mx, my = 6.4, -87.1   # trùng miệng rig._rig_face (đầu tâm (0,-92))
    if mouth in shapes:
        rx, ry = shapes[mouth]
        ctx.save(); ctx.translate(mx, my); ctx.scale(rx / 2, ry / 2); ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
        ctx.set_source_rgb(0.28, 0.06, 0.05); ctx.fill()
    else:
        bend = {"smile": -0.8, "sad": 0.7}.get(expr, 0.0)
        ctx.move_to(mx - 1.6, my + bend * 0.5); ctx.curve_to(mx - 0.5, my - bend * 0.4, mx + 0.5, my - bend * 0.4, mx + 1.6, my + bend * 0.5)
        ctx.set_line_width(0.8); ctx.set_source_rgb(0.30, 0.10, 0.08); ctx.stroke()
    ctx.restore()
