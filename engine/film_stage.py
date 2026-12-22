# -*- coding: utf-8 -*-
"""Sân khấu nhiều lớp (2.5D) cho cảnh phim không phải trận — dùng bởi engine/film_scene.py.

- Nạp bối cảnh BC từ engine/assets/settings/<BC>.py (nạp lại khi file đổi mtime), vẽ từng lớp
  sky/far/mid/near MỘT lần ở độ phân giải cần (có lề ngang để lia máy), lớp nào có chuyển động
  thì vẽ lại theo nhịp thấp; ghép lớp bằng ma trận mẫu (parallax theo độ sâu).
- Dò mặt đất đứng (floor) và dải mặt nước của bối cảnh để đặt nhân vật, thuyền, cò.
- Hồ sơ ánh sáng đọc từ chữ "light" của kịch bản (bình minh, nắng, xám, đèn…) → tod của tài sản,
  hướng nguồn sáng, màu khóa/viền, sương, tia nắng; lớp chỉnh màu (grade) dựng sẵn một lần.
- Thiếu tài sản bối cảnh → nền thủ tục trung tính theo loại (sông, thành, nội cảnh…) + cảnh báo.
"""
import importlib.util
import json
import math
import zlib
import os
import random
import re

import cairo
import numpy as np

from .core import hex2rgb, mix, clamp, smooth

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ASSET_DIR = os.path.join(ROOT, "engine", "assets")
TAU = math.tau

# ---------------------------------------------------------------- dữ liệu và tài sản
_data_cache = {}
_mod_cache = {}


def load_data(name):
    if name not in _data_cache:
        p = os.path.join(ROOT, "data", name + ".json")
        try:
            with open(p, encoding="utf-8") as f:
                _data_cache[name] = json.load(f)
        except (OSError, ValueError):
            _data_cache[name] = {}
    return _data_cache[name]


def load_asset(kind, iid):
    """Nạp engine/assets/<kind>/<iid>.py; nạp lại nếu file đổi (tác nhân khác đang sửa tài sản).
    Trả (module|None, lỗi|None). Lỗi nạp lại giữ bản cũ còn chạy được."""
    if not iid or not re.match(r"^[A-Za-z0-9_]+$", str(iid)):
        return None, "missing"
    p = os.path.join(ASSET_DIR, kind, f"{iid}.py")
    if not os.path.exists(p):
        return None, "missing"
    try:
        mt = os.path.getmtime(p)
    except OSError:
        return None, "missing"
    hit = _mod_cache.get((kind, iid))
    if hit and hit[0] == mt:
        return hit[1], None
    try:
        spec = importlib.util.spec_from_file_location(f"film_asset_{kind}_{iid}_{int(mt * 1000)}", p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not callable(getattr(mod, "draw", None)):
            raise AttributeError("không có hàm draw()")
    except Exception as e:  # noqa: BLE001 — tài sản do tác nhân khác viết, có thể đang dở
        if hit:
            return hit[1], f"nạp lại lỗi ({e}); dùng bản trước"
        return None, f"lỗi nạp ({e})"
    _mod_cache[(kind, iid)] = (mt, mod)
    return mod, None


# ---------------------------------------------------------------- ánh sáng
SEAFLOOR_VERSION = "seafloor-1"   # lớp gần là nước tới tận chân người (BC45 vịnh đảo đá): người đứng giữa biển → dải bờ
                                  # đá gần cho người đứng; thuyền/cò giữ trên mặt nước phía sau (22/12, P29 máy 3)
MOAT_VERSION = "moat-1"     # bối cảnh không xếp loại sông mà có hào/sông vẽ sẵn sát chỗ đứng (BC30 Ung Châu, BC13 Long
                            # Biên): người đứng lùi sâu hiện ngay trên mặt nước → giữ chân người trên bờ gần (22/12, P17)


class LightProfile:
    """Đọc chữ ánh sáng của cảnh (tiếng Việt) thành tham số dựng."""

    VERSION = 3

    def __init__(self, text="", setting=None, v=None):
        s = (text or "").lower()
        setting = setting or {}
        v = self.VERSION if v is None else v
        self.v = v
        weather = (setting.get("gio_thoi_tiet") or "").lower()
        self.text = text or ""

        def has(*ws):
            return any(w in s for w in ws)

        if has("đêm", "trăng", "khuya", "đuốc đêm"):
            tod = "night"
        elif has("bình minh", "rạng", "sớm", "hừng"):
            tod = "dawn"
        elif has("hoàng hôn", "chiều", "xế", "tà dương"):
            tod = "dusk"
        elif v >= 3 and has("cuối ngày", "chạng vạng", "ngả bóng", "nắng tắt", "sẩm"):
            # 21/12, báo cáo P41-S12: "Ánh ấm cuối ngày" bị dựng thành ánh sáng buổi sáng
            tod = "dusk"
        elif has("trưa", "nắng gắt"):
            tod = "noon"
        elif v >= 2 and has("sắp sáng", "rạng sáng", "tảng sáng", "trời hửng"):
            tod = "dawn"
        elif v >= 2 and (has("sáng dịu", "trời sáng", "buổi sáng", "ban ngày", "nắng", "ánh ngày", "sáng rõ",
                             "trời trong", "sáng trong") or (v >= 3 and re.match(r"\s*sáng\b", s))):
            # v3, báo cáo P06-S11: "Sáng yên, mặt nước phản vàng" ở bối cảnh mặc định đêm (BC14) dựng thành đêm
            # 21/12, báo cáo P11: "Sáng dịu trên sân thành" ở bối cảnh mặc định đêm (BC20) bị dựng thành đêm tối
            tod = "morning"
        elif "đêm" in weather:
            tod = "night"
        elif "chiều" in weather:
            tod = "dusk"
        elif "sáng" in weather or "bình minh" in weather:
            tod = "morning"
        else:
            tod = "morning"
        self.tod = tod
        self.side = 1 if tod in ("dusk", "night") else -1      # nguồn sáng: -1 trái, +1 phải
        self.overcast = 0.0
        if has("xám", "âm u", "u ám", "mây thấp", "mây tối", "mưa", "đục"):
            self.overcast = 0.55
        elif has("mây", "sương", "mờ", "hơi nước", "tản", "nhạt"):
            self.overcast = 0.3
        if "mưa" in weather:
            self.overcast = max(self.overcast, 0.5)
        self.rain = "mưa" in s or "mưa" in weather
        self.sunny = has("nắng", "vàng", "ánh sớm", "ấm") and self.overcast < 0.5 and tod != "night"
        self.cool = has("lạnh", "xanh xám", "xám xanh", "ánh lạnh", "màu lạnh")
        self.rim = 0.85 if has("viền") else (0.6 if self.sunny else 0.4)
        self.practical = has("đèn", "đuốc", "lửa", "nến")
        self.mist = has("sương", "hơi nước", "mờ") or (tod == "dawn")
        self.rays = (self.sunny or has("qua lau", "qua tán", "qua cửa", "xuyên", "qua phên", "ló")) and tod != "night"
        key = {"dawn": (1.0, 0.74, 0.46), "morning": (1.0, 0.90, 0.70), "noon": (1.0, 0.97, 0.88),
               "dusk": (1.0, 0.64, 0.36), "night": (0.62, 0.76, 1.0)}[tod]
        if self.cool:
            key = mix(key, (0.78, 0.88, 1.0), 0.45)
        self.key = key
        amb = {"dawn": (0.42, 0.38, 0.55), "morning": (0.55, 0.62, 0.72), "noon": (0.70, 0.74, 0.78),
               "dusk": (0.45, 0.30, 0.42), "night": (0.10, 0.16, 0.34)}[tod]
        if self.overcast:
            amb = mix(amb, (0.62, 0.66, 0.70), self.overcast)
        self.amb = amb
        self.amb_a = {"dawn": 0.16, "morning": 0.07, "noon": 0.04, "dusk": 0.16, "night": 0.38}[tod] + 0.06 * self.overcast
        if v >= 2 and tod == "night" and setting.get("preset") in ("palace", "temple", "tomb"):
            # sân/điện về đêm có đèn lồng, đuốc: bớt lớp tối phủ khung (báo cáo P11/P12: L≈52–65, khó xem)
            self.amb_a *= 0.62
            self.practical = True
            self.lifted = True
        self.key_a = (0.20 if self.sunny else 0.12) * (1.0 - 0.6 * self.overcast)
        self.shadow_a = 0.20 + (0.06 if self.sunny else 0.0) - 0.08 * self.overcast
        self.rim_a = self.rim * (1.0 - 0.55 * self.overcast) * (0.6 if tod == "night" else 1.0)
        # ấm/lạnh của chữ ánh sáng (−1 lạnh … +1 ấm) cho lớp chỉnh màu toàn khung
        warm = sum(1 for w in ("ấm", "vàng", "nắng", "đèn", "lửa", "nến", "bếp", "hoàng hôn", "chiều",
                               "bình minh", "hồng", "son") if w in s)
        cold = sum(1 for w in ("lạnh", "xanh", "xám", "đêm", "trăng", "mưa", "sương", "u ám", "tái") if w in s)
        base = {"dawn": 0.35, "morning": 0.1, "noon": 0.0, "dusk": 0.55, "night": -0.6}[tod]
        self.warmth = clamp(base + 0.35 * (warm - cold), -1.0, 1.0)

    def key_id(self):
        return (self.tod, self.side, round(self.overcast, 2), self.sunny, self.cool, round(self.rim, 2))


def moon_lift(light, interior):
    """đêm ngoài trời không đèn (LightProfile v3): Grade bỏ lớp hạ tối, vignette nhẹ hơn và nâng phơi sáng."""
    return (getattr(light, "v", 0) >= 3 and not interior and light.tod == "night"
            and not getattr(light, "lifted", False))


def day_exterior(light, interior):
    """ngoại cảnh ban ngày trời quang/ít mây (LightProfile v3): Grade thêm bóng mây trôi và tương phản theo hướng
    nắng (21/12, báo cáo P41: ánh sáng ban ngày phẳng đều, ít chiều sâu)."""
    return (getattr(light, "v", 0) >= 3 and not interior and light.tod in ("morning", "noon")
            and light.overcast < 0.5 and not light.rain)


# ---------------------------------------------------------------- sân khấu
class Stage:
    MARGIN = 0.16
    DEPTH = {"sky": 0.08, "far": 0.32, "mid": 0.68, "near": 1.0}
    CAP = {"sky": 1.25, "far": 1.5, "mid": 2.0, "near": 2.5}
    ANIM_FPS = 8.0

    def __init__(self, setting_id, W, H, light, warnings=None, seed=1, opts=None):
        self.W, self.H = W, H
        self.sid = setting_id or ""
        # tham số biến thể của tài sản bối cảnh, vd {"variant": "lang"} hay {"variant": "noi_that", "den": True}
        self.opts = dict(opts or {})
        self.light = light
        self.warn = warnings if warnings is not None else []
        self.seed = seed
        self.m = int(round(W * self.MARGIN))
        self.SW = W + 2 * self.m
        self.info = load_data("settings").get(self.sid, {})
        self.kind = self.info.get("loai", "")
        self.preset = self.info.get("preset", "")
        self.mod, err = load_asset("settings", self.sid)
        if err == "missing":
            self.warn.append(f"thiếu tài sản bối cảnh {self.sid or '(trống)'}; dùng nền thủ tục trung tính")
        elif err:
            self.warn.append(f"bối cảnh {self.sid}: {err}")
        meta = getattr(self.mod, "META", {}) if self.mod else {}
        self.layers = [l for l in meta.get("layers", ["sky", "far", "mid", "near"])
                       if l in self.DEPTH] or ["sky", "far", "mid", "near"]
        self.interior = self.interior_of(self.sid, self.opts)
        self.watery = self.kind in ("Sông", "Biển", "Đầm lầy", "Đồng lầy") or "river" in self.preset or "sea" in self.preset
        self._static = {}
        self._anim = {}
        self._broken = set()
        self._near_top = None
        self.animated = self._probe_animation()
        self.floor = self._detect_floor()
        self.water = self._detect_water() if self.watery else None
        self.moat = self._detect_moat() if (MOAT_VERSION and not self.watery and not self.interior) else None
        self.shore = None
        self.water_fallback = False
        if self.watery and self.water is None and getattr(light, "tod", "morning") != "morning":
            # hoàng hôn/đêm: chỉnh màu làm mặt nước ngả tím/cam nên không nhận ra dải nước → dò trên bản vẽ ban
            # ngày của cùng bối cảnh (hình học không đổi theo giờ) để vẫn có thuyền chèo, cò (21/12, báo cáo P22)
            tod = light.tod
            try:
                light.tod = "morning"
                self.water = self._detect_water()
            finally:
                light.tod = tod
            self.water_fallback = self.water is not None

    @staticmethod
    def interior_of(sid, opts=None):
        info = load_data("settings").get(sid or "", {})
        return (info.get("loai", "") == "Nội cảnh" or info.get("preset", "") in ("palace", "temple", "tomb")
                or str((opts or {}).get("variant", "")).startswith("noi"))

    # ------------------------------------------------ vẽ lớp
    def _draw_layer(self, ctx, name, t):
        if self.mod is not None and name not in self._broken:
            try:
                ctx.save()
                try:
                    self.mod.draw(ctx, self.SW, self.H, t=t, cam_x=0.0, layer=name, tod=self.light.tod, **self.opts)
                except TypeError as e:
                    if not self.opts:
                        raise
                    # tài sản chưa nhận tham số biến thể → hình mặc định
                    self.warn.append(f"bối cảnh {self.sid} không nhận {self.opts} ({e}); dùng hình mặc định")
                    self.opts = {}
                    ctx.restore(); ctx.save()
                    ctx.save(); ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.restore()
                    self.mod.draw(ctx, self.SW, self.H, t=t, cam_x=0.0, layer=name, tod=self.light.tod)
                ctx.restore()
                return
            except Exception as e:  # noqa: BLE001
                ctx.restore()
                self._broken.add(name)
                self.warn.append(f"bối cảnh {self.sid} lớp {name} lỗi ({e}); thay nền thủ tục")
                ctx.save(); ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.restore()
        _procedural_layer(ctx, self, name, t)

    def render_layer(self, name, t, R):
        w, h = max(2, int(math.ceil(self.SW * R))), max(2, int(math.ceil(self.H * R)))
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        ctx = cairo.Context(surf)
        ctx.scale(R, R)
        self._draw_layer(ctx, name, t)
        surf.flush()
        return surf

    def _probe_animation(self):
        out = {}
        R = 0.2
        for name in self.layers:
            a = _surf_array(self.render_layer(name, 0.0, R)).astype(np.int16)
            b = _surf_array(self.render_layer(name, 1.37, R)).astype(np.int16)
            out[name] = float(np.abs(a - b).mean()) > 0.15
        return out

    def layer(self, name, t, zoom_needed):
        """Bề mặt lớp và tỉ lệ R của nó. Lớp tĩnh vẽ một lần cho mỗi mức R."""
        cap = self.CAP[name]
        R = 1.0 if zoom_needed <= 1.08 else min(cap, max(1.0, math.ceil(zoom_needed * 2) / 2))
        if not self.animated.get(name):
            key = (name, R)
            if key not in self._static:
                self._static[key] = self.render_layer(name, 0.0, R)
            return self._static[key], R
        R = min(R, 1.5)
        tq = math.floor(t * self.ANIM_FPS) / self.ANIM_FPS
        hit = self._anim.get(name)
        if hit is None or hit[0] != tq or hit[1] != R:
            hit = (tq, R, self.render_layer(name, tq, R))
            self._anim[name] = hit
        return hit[2], hit[1]

    # ------------------------------------------------ camera / chiếu
    def clamp_cam(self, cx, cy, z):
        z = max(1.0, z)
        hw, hh = self.W / (2 * z), self.H / (2 * z)
        cx = clamp(cx, -self.m + hw, self.W + self.m - hw)
        cy = clamp(cy, hh, self.H - hh)
        return cx, cy, z

    def plane(self, cam, d):
        """(tâm lớp lcx, lcy, độ phóng zd) của mặt phẳng độ sâu d."""
        cx, cy, z = cam
        zd = 1.0 + (z - 1.0) * d
        return self.W / 2 + (cx - self.W / 2) * d, self.H / 2 + (cy - self.H / 2) * d, zd

    def project(self, cam, x, y, d=1.0):
        lcx, lcy, zd = self.plane(cam, d)
        return (x - lcx) * zd + self.W / 2, (y - lcy) * zd + self.H / 2, zd

    def draw_layers(self, ctx, cam, t, names, out_scale=1.0, alpha=1.0):
        for name in names:
            if name not in self.layers:
                continue
            lcx, lcy, zd = self.plane(cam, self.DEPTH[name])
            surf, R = self.layer(name, t, zd * out_scale)
            k = R / (zd * out_scale)
            pat = cairo.SurfacePattern(surf)
            pat.set_filter(cairo.FILTER_BILINEAR)
            pat.set_extend(cairo.EXTEND_PAD)
            pat.set_matrix(cairo.Matrix(xx=k, yy=k,
                                        x0=R * (lcx + self.m - self.W / (2 * zd)),
                                        y0=R * (lcy - self.H / (2 * zd))))
            ctx.set_source(pat)
            if alpha >= 0.999:
                ctx.paint()
            else:
                ctx.paint_with_alpha(alpha)

    def solid_bottom(self, name="mid"):
        """hàng y (tọa độ lớp) mà từ đó lên trên lớp `name` còn phủ kín ≥ 98 % bề ngang; None nếu không có lớp.
        Dùng khi bỏ lớp near: đáy khung không được thấp hơn hàng này (nếu không sẽ hở dải nền)."""
        cache = self.__dict__.setdefault("_solid_bottom", {})
        if name in cache:
            return cache[name]
        if name not in self.layers:
            cache[name] = None
            return None
        R = 0.25
        img = _surf_array(self.render_layer(name, 0.0, R)).astype(np.float32)
        a = img[..., 3] / 255.0
        cov = (a > 0.5).mean(axis=1)
        ok = np.nonzero(cov >= 0.98)[0]
        cache[name] = float(ok.max() + 1) / R if ok.size else None
        if ok.size:
            # màu (đã khử alpha) của vài hàng cuối phủ kín: dùng làm dải bờ khi đáy khung vượt quá lớp
            rows = img[max(0, ok.max() - 7):max(1, ok.max() - 3)]      # trên mép viền cuối lớp vài hàng
            al = np.clip(rows[..., 3:4], 1, 255)
            rgb = (rows[..., :3] / al).reshape(-1, 3).mean(axis=0)
            self.__dict__.setdefault("_bottom_rgb", {})[name] = tuple(float(v) for v in rgb[::-1])  # BGRA → RGB
        return cache[name]

    def bottom_rgb(self, name="mid"):
        self.solid_bottom(name)
        return self.__dict__.get("_bottom_rgb", {}).get(name)

    # ------------------------------------------------ dò mặt đất, mặt nước
    def _detect_floor(self):
        H = self.H
        over = {"BC22": 0.935}
        if self.sid in over and not self.opts.get("variant"):
            return over[self.sid] * H
        R = 0.25
        if "near" in self.layers:
            a = _surf_array(self.render_layer("near", 0.0, R))[..., 3].astype(np.float32) / 255.0
            h, w = a.shape
            # mép trên tiền cảnh theo từng cột (để đặt cò/thuyền không bị bờ gần che chân)
            ys = np.arange(h)[:, None]
            mask = (a > 0.5) & (ys > h * 0.40)
            first = np.where(mask.any(axis=0), mask.argmax(axis=0), h)
            self._near_top = (first.astype(np.float32) / R, R)
            cols = range(int(w * 0.30), int(w * 0.70), 2)
            tops = []
            y0 = int(h * 0.55)
            for c in cols:
                col = a[y0:, c]
                op = col > 0.6
                if not op.any():
                    continue
                # hàng đầu tiên mà phía dưới nó gần như kín đến đáy
                idx = np.nonzero(op)[0]
                for i in idx:
                    if op[i:].mean() > 0.85:
                        tops.append(y0 + i)
                        break
            if len(tops) > len(cols) * 0.3:
                top = float(np.median(tops)) / h
                f = top + 0.03
                if 0.70 <= f <= 0.97:
                    return f * H
        return 0.92 * H

    def sea_underfoot(self):
        """lớp gần ở hàng chân người là nước (bối cảnh biển/sông không vẽ bờ gần). Dò dưới ánh sáng ban ngày: hình
        học không đổi theo giờ, ban đêm cả lớp ngả lam/tím."""
        if not self.watery or self.interior or "near" not in self.layers:
            return False
        tod = getattr(self.light, "tod", "morning")
        try:
            self.light.tod = "morning"
            R = 0.25
            arr = _surf_array(self.render_layer("near", 0.0, R)).astype(np.float32) / 255.0
        finally:
            self.light.tod = tod
        h, w = arr.shape[:2]
        row = min(h - 1, max(0, int((self.floor - 0.01 * self.H) * R)))
        b, g, r, a = (arr[row, int(w * 0.2):int(w * 0.8), i] for i in range(4))
        aa = np.maximum(a, 1e-3)
        return float(((b / aa > r / aa + 0.05) & (b / aa > 0.25) & (a > 0.6)).mean()) > 0.5

    def dry_top(self):
        """harborlife-1: mép trên (px sân khấu) của dải khô dưới chân người ở lớp gần (cầu tàu, bến gỗ) trước mặt
        nước; None khi chân người là nước. Dò dưới ánh sáng ban ngày như sea_underfoot."""
        if not self.watery or self.interior or "near" not in self.layers:
            return None
        tod = getattr(self.light, "tod", "morning")
        try:
            self.light.tod = "morning"
            R = 0.25
            arr = _surf_array(self.render_layer("near", 0.0, R)).astype(np.float32) / 255.0
        finally:
            self.light.tod = tod
        h, w = arr.shape[:2]
        row = min(h - 1, max(0, int((self.floor - 0.01 * self.H) * R)))

        def wet(i):
            b, g, r, a = (arr[i, int(w * 0.2):int(w * 0.8), k] for k in range(4))
            aa = np.maximum(a, 1e-3)
            dry = (a > 0.6) & ~((b / aa > r / aa + 0.05) & (b / aa > 0.25))
            return float(dry.mean()) < 0.5
        if wet(row):
            return None
        i = row
        while i > 0 and not wet(i - 1):
            i -= 1
        return i / R

    def apply_shore(self):
        """seafloor-1: dải bờ gần từ shore (px sân khấu) xuống đáy; dải nước cho thuyền/cò dừng phía trên bờ."""
        self.shore = self.floor - 0.12 * self.H
        if self.water:
            self.water = (self.water[0], min(self.water[1], self.shore - 0.015 * self.H))

    def _detect_water(self):
        if "mid" not in self.layers:
            return None
        R = 0.25
        arr = _surf_array(self.render_layer("mid", 0.0, R)).astype(np.float32) / 255.0
        h, w = arr.shape[:2]
        b, g, r, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
        aa = np.maximum(a, 1e-3)
        bl = ((b / aa > r / aa + 0.05) & (b / aa > 0.25) & (a > 0.6))
        frac = bl[:, int(w * 0.2):int(w * 0.8)].mean(axis=1)
        rows = frac > 0.35
        best, cur = None, None
        for i, v in enumerate(rows):
            if v and i > h * 0.35:
                cur = [i, i] if cur is None else [cur[0], i]
            else:
                if cur and (best is None or cur[1] - cur[0] > best[1] - best[0]):
                    best = cur
                cur = None
        if cur and (best is None or cur[1] - cur[0] > best[1] - best[0]):
            best = cur
        if not best or (best[1] - best[0]) < h * 0.06:
            return None
        # độ rối từng hàng trong dải nước (cọc, thuyền vẽ sẵn…) để đặt thuyền/cò vào chỗ trống
        self._clutter = (1.0 - frac, h)
        y0, y1 = best[0] / h * self.H, (best[1] + 1) / h * self.H
        return (y0, min(y1, self.floor - 0.02 * self.H))

    def _detect_moat(self):
        """(y0, y1) dải nước (hào, sông) trong lớp giữa của bối cảnh không xếp loại sông, hoặc None. Dò dưới ánh sáng
        ban ngày (hình học không đổi theo giờ; ban đêm cả lớp ngả lam) và chỉ nhận màu nước rõ: lam hơn lục ≥ 0,06,
        lam hơn đỏ ≥ 0,18 (sườn đồi xám lục BC64, sương trại BC52 không tính)."""
        tod = getattr(self.light, "tod", "morning")
        clut = getattr(self, "_clutter", None)
        try:
            self.light.tod = "morning"
            w = self._detect_water()
            if not w:
                return None
            arr = _surf_array(self.render_layer("mid", 0.0, 0.25)).astype(np.float32) / 255.0
            h, wd = arr.shape[:2]
            y0, y1 = int(w[0] / self.H * h), max(int(w[0] / self.H * h) + 1, int(w[1] / self.H * h))
            band = arr[y0:y1, int(wd * 0.2):int(wd * 0.8)]
            aa = np.maximum(band[..., 3], 1e-3)
            b, g, r = (band[..., 0] / aa).mean(), (band[..., 1] / aa).mean(), (band[..., 2] / aa).mean()
            return w if (b - g >= 0.06 and b - r >= 0.18) else None
        except Exception:
            return None
        finally:
            self.light.tod = tod
            if clut is None:
                self.__dict__.pop("_clutter", None)
            else:
                self._clutter = clut

    def near_top_at(self, x0, x1=None):
        """mép trên (nhỏ nhất) của lớp tiền cảnh trong khoảng x sân khấu [x0, x1]."""
        nt = getattr(self, "_near_top", None)
        if nt is None:
            return self.floor
        arr, R = nt
        x1 = x0 if x1 is None else x1
        a = int(clamp((x0 + self.m) * R, 0, len(arr) - 1))
        b = int(clamp((x1 + self.m) * R, 0, len(arr) - 1))
        return float(arr[min(a, b):max(a, b) + 1].min())

    def clutter_at(self, y, height=0.04):
        clutter, h = getattr(self, "_clutter", (None, 0))
        if clutter is None:
            return 0.0
        yy = int(y / self.H * h)
        win = max(1, int(height * h))
        return float(clutter[max(0, yy - win):yy + 1].mean())

    def clean_line(self, prefer="far", height=0.04, limit=None):
        """hàng y (đáy) trong dải nước có ít vật cản nhất cho một vật cao `height`·H."""
        if not self.water:
            return None
        clutter, h = getattr(self, "_clutter", (None, 0))
        y0, y1 = self.water
        if clutter is None:
            return y0 + (0.15 if prefer == "far" else 0.85) * (y1 - y0)
        if limit is not None:
            y1 = min(y1, limit)
            if y1 <= y0:
                return None
        a, b = int(y0 / self.H * h), int(y1 / self.H * h)
        win = max(1, int(height * h))
        best, by = None, None
        for yy in range(a + win, b):
            c = float(clutter[yy - win:yy + 1].mean())
            pos = (yy - a) / max(1, b - a)
            score = c + 0.08 * (pos if prefer == "far" else 1 - pos)
            if best is None or score < best:
                best, by = score, yy
        return (by + 0.5) / h * self.H if by is not None else None


def _box_blur(surf, passes=2):
    """làm mờ hộp tách trục tại chỗ bằng numpy."""
    surf.flush()
    w, h, st = surf.get_width(), surf.get_height(), surf.get_stride()
    buf = np.ndarray((h, st // 4, 4), dtype=np.uint8, buffer=surf.get_data())
    a = buf[:, :w, :].astype(np.float32)
    for _ in range(passes):
        a[:, 1:-1] = (a[:, :-2] + a[:, 1:-1] + a[:, 2:]) / 3.0
        a[1:-1, :] = (a[:-2, :] + a[1:-1, :] + a[2:, :]) / 3.0
    buf[:, :w, :] = np.clip(a + 0.5, 0, 255).astype(np.uint8)
    surf.mark_dirty()


def _surf_array(surf):
    surf.flush()
    w, h, st = surf.get_width(), surf.get_height(), surf.get_stride()
    arr = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(h, st)[:, :w * 4].reshape(h, w, 4)
    return arr.copy()


# ---------------------------------------------------------------- nền thủ tục (thiếu tài sản)
_PAL = {
    "dawn": ("455577", "ffc682", "6f6a7d", "4a4f4a", "3a3329"),
    "morning": ("4f87b0", "e8e2c6", "6f8f8a", "4d6b45", "4a3a28"),
    "noon": ("3d82b8", "dfeaea", "77968d", "56744a", "4f3d2a"),
    "dusk": ("4a3352", "f2945a", "6a5466", "4a4440", "3a2a22"),
    "night": ("0b1730", "3c557a", "26364a", "1d2a2a", "18150f"),
}


def _procedural_layer(ctx, st, name, t):
    W, H = st.SW, st.H
    top, hor, far, mid, gnd = (hex2rgb(c) for c in _PAL.get(st.light.tod, _PAL["morning"]))
    rng = random.Random(zlib.crc32(f"{st.sid}/{name}".encode("utf-8")) & 0xFFFF)
    hz = 0.5 * H
    if name == "sky":
        g = cairo.LinearGradient(0, 0, 0, hz)
        g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *hor)
        ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
        if st.interior:
            ctx.rectangle(0, 0, W, H); ctx.set_source_rgb(*mix(gnd, (0.55, 0.42, 0.30), 0.6)); ctx.fill()
        return
    if name == "far":
        if st.interior:
            # vách gỗ, cột
            ctx.set_source_rgb(*mix(gnd, (0.45, 0.30, 0.20), 0.5)); ctx.rectangle(0, H * 0.12, W, H * 0.8); ctx.fill()
            for i in range(9):
                x = (i + 0.5) * W / 9
                ctx.set_source_rgb(0.28, 0.14, 0.08); ctx.rectangle(x - H * 0.02, H * 0.1, H * 0.04, H * 0.8); ctx.fill()
            return
        ctx.move_to(0, hz)
        x = 0
        while x <= W:
            ctx.line_to(x, hz - H * (0.06 + 0.10 * rng.random()))
            x += H * 0.12
        ctx.line_to(W, hz); ctx.line_to(W, H * 0.6); ctx.line_to(0, H * 0.6); ctx.close_path()
        ctx.set_source_rgb(*mix(far, hor, 0.35)); ctx.fill()
        return
    if name == "mid":
        if st.interior:
            return
        if st.watery:
            g = cairo.LinearGradient(0, hz, 0, H)
            g.add_color_stop_rgb(0, *mix(hor, (0.35, 0.55, 0.70), 0.6)); g.add_color_stop_rgb(1, 0.18, 0.32, 0.42)
            ctx.rectangle(0, hz, W, H - hz); ctx.set_source(g); ctx.fill()
        else:
            ctx.rectangle(0, hz, W, H - hz); ctx.set_source_rgb(*mid); ctx.fill()
            if st.kind in ("Thành", "Đồn", "Ải"):
                ctx.rectangle(0, hz - H * 0.10, W, H * 0.12); ctx.set_source_rgb(0.55, 0.45, 0.35); ctx.fill()
        return
    if name == "near":
        y = 0.86 * H
        g = cairo.LinearGradient(0, y, 0, H)
        g.add_color_stop_rgb(0, *gnd); g.add_color_stop_rgb(1, *mix(gnd, (0, 0, 0), 0.35))
        ctx.rectangle(0, y, W, H - y); ctx.set_source(g); ctx.fill()


# ---------------------------------------------------------------- chỉnh màu toàn khung
class Grade:
    """Lớp chỉnh màu dựng sẵn: khóa ấm phía nguồn sáng, lạnh phía tối, sương chân trời, vignette.
    Tia nắng (nếu có) là bề mặt riêng, cường độ dao động chậm theo t."""

    CLOUD_PERIOD = 75.0          # giây để một bóng mây trôi qua hết khung
    MOON_GAIN = (0.30, 0.31, 0.33)   # đêm ngoài trời: phơi sáng ×~1,45, hơi lạnh

    def __init__(self, W, H, light, horizon=0.5, interior=False):
        self.W, self.H, self.L = W, H, light
        self.horizon = horizon
        self.day = day_exterior(light, interior)
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(self.surf)
        L = light
        side = L.side
        x_l = 0 if side < 0 else W
        x_s = W - x_l
        # ánh khóa ấm bên nguồn sáng
        g = cairo.LinearGradient(x_l, 0, x_s, 0)
        g.add_color_stop_rgba(0, *L.key, 0.16 * (1 - 0.5 * L.overcast) * (1.3 if L.sunny else 1.0))
        g.add_color_stop_rgba(0.55, *L.key, 0.0)
        g.add_color_stop_rgba(1, 0.05, 0.08, 0.16, 0.12 + 0.08 * (L.tod in ("dusk", "night")))
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
        # sương chân trời
        hz = horizon * H
        haze = (0.05 + 0.12 * L.overcast + (0.06 if L.mist else 0.0)) * (0.5 if interior else 1.0)
        hc = mix(L.key, (0.85, 0.88, 0.90), 0.6)
        if L.tod == "night":
            # đêm: sương chân trời tối và lạnh, mỏng (dải sáng xám làm cảnh đêm 'phẳng')
            haze *= 0.4
            hc = mix(L.key, (0.30, 0.36, 0.50), 0.6)
        g = cairo.LinearGradient(0, hz - H * 0.22, 0, hz + H * 0.16)
        g.add_color_stop_rgba(0, *hc, 0)
        g.add_color_stop_rgba(0.6, *hc, haze)
        g.add_color_stop_rgba(1, *hc, 0)
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
        # trời u: phủ xám nhẹ giảm bão hòa
        if L.overcast > 0:
            c.rectangle(0, 0, W, H); c.set_source_rgba(0.55, 0.58, 0.62, 0.10 * L.overcast); c.fill()
        lifted = getattr(L, "lifted", False)     # đêm ở sân/điện có đèn: không hạ thêm, vignette nhẹ hơn
        # v3: đêm ngoài trời không đèn tối hơn hẳn cảnh đêm của bộ dựng trận (độ sáng TB ~30 so với ~55/255, P06):
        # bỏ lớp hạ tối, vignette nhẹ hơn, nâng phơi sáng ánh trăng ở apply()
        self.moonlift = moon_lift(L, interior)
        if L.tod == "night" and not lifted and not self.moonlift:
            # bối cảnh đã tự vẽ bảng màu đêm: chỉ hạ thêm nhẹ, giữ tương phản lửa/trăng
            c.rectangle(0, 0, W, H); c.set_source_rgba(0.02, 0.05, 0.14, 0.12); c.fill()
        # vignette
        r = math.hypot(W, H) / 2
        g = cairo.RadialGradient(W / 2, H * 0.48, r * 0.45, W / 2, H * 0.5, r * 1.05)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0.02, 0.01, 0.03,
                              0.42 if L.tod != "night" else (0.38 if (lifted or self.moonlift) else 0.50))
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
        self.surf.flush()
        self.tone = self._tone(interior)
        self.rays = self._rays() if L.rays else None
        self.glow = self._practical() if L.practical else None
        self.clouds = self._cloud_shadows() if self.day else None

    def _tone(self, interior):
        """lớp hòa trộn OVERLAY (xám 0,5 = không đổi): ấm/lạnh theo chữ ánh sáng, sáng hơn phía nguồn
        sáng, tối dần về đáy khung (neo nhân vật xuống đất), tăng tương phản chống 'sương phẳng'."""
        W, H, L = self.W, self.H, self.L
        q = 0.125
        w, h = int(W * q) + 2, int(H * q) + 2
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(s)
        wm = L.warmth
        tint = (0.5 + 0.035 * wm, 0.5 + 0.004 * wm, 0.5 - 0.04 * wm)
        c.set_source_rgb(*tint); c.paint()
        # phía nguồn sáng sáng hơn, phía kia tối và lạnh hơn
        x_l = 0 if L.side < 0 else w
        g = cairo.LinearGradient(x_l, 0, w - x_l, 0)
        day = getattr(self, "day", False)
        hi = mix(tint, mix(L.key, (1, 1, 1), 0.3), 0.28 if day else 0.18)
        lo = mix(tint, (0.36, 0.40, 0.50), 0.62 if day else 0.55)
        k = 0.85 if interior else (0.55 + 0.35 * (1 - L.overcast))
        g.add_color_stop_rgba(0, *hi, 0.9 * k)
        g.add_color_stop_rgba(0.5, *tint, 0.0)
        g.add_color_stop_rgba(1, *lo, 0.75 * k)
        c.set_source(g); c.paint()
        # đáy khung tối nhẹ (đất), đỉnh giữ nguyên
        g = cairo.LinearGradient(0, h * (0.5 if day else 0.55), 0, h)
        g.add_color_stop_rgba(0, 0.5, 0.5, 0.5, 0.0)
        g.add_color_stop_rgba(1, *((0.33, 0.32, 0.36, 0.95) if day else (0.36, 0.35, 0.38, 0.8)))
        c.set_source(g); c.paint()
        if day:
            # ngoại cảnh ngày: đỉnh trời đậm hơn chân trời (chiều sâu khí quyển) thay vì một mảng sáng đều
            g = cairo.LinearGradient(0, 0, 0, h * self.horizon * 0.8)
            g.add_color_stop_rgba(0, 0.42, 0.44, 0.50, 0.75)
            g.add_color_stop_rgba(1, 0.5, 0.5, 0.5, 0.0)
            c.set_source(g); c.paint()
        s.flush()
        big = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        bc = cairo.Context(big)
        bc.scale(W / (w - 2.0), H / (h - 2.0))
        bc.set_source_surface(s, 0, 0); bc.get_source().set_filter(cairo.FILTER_BILINEAR); bc.paint()
        big.flush()
        return big

    def _cloud_shadows(self):
        """bóng mây trên mặt đất (dưới chân trời), vẽ một lần trên bề mặt rộng gấp đôi khung, lặp tuần hoàn theo
        chiều ngang để trôi chậm theo t. Bóng gần (thấp trong khung) to hơn bóng xa (phối cảnh)."""
        W0, H0, L = self.W, self.H, self.L
        q = 0.25
        W, H = int(W0 * q) + 1, int(H0 * q) + 1
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * W, H)
        c = cairo.Context(s)
        rng = random.Random(11)
        a = 0.30 if L.sunny else 0.24
        col = (0.04, 0.07, 0.15)
        hz = self.horizon * H
        for i in range(4):
            depth = (i + 0.5 + rng.uniform(-0.3, 0.3)) / 4.0          # 0 xa … 1 gần
            cy = hz + (H - hz) * (0.12 + 0.95 * depth)
            rx = W * (0.22 + 0.30 * depth) * rng.uniform(0.85, 1.15)
            ry = (H - hz) * (0.07 + 0.16 * depth)
            cx = W * (i / 4.0 + rng.uniform(0.0, 0.15))
            for dx in (0, W):        # vẽ hai lần cách một khung: bề mặt tuần hoàn khi trôi
                c.save()
                c.translate(cx + dx, cy); c.scale(rx, ry)
                g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
                g.add_color_stop_rgba(0, *col, a)
                g.add_color_stop_rgba(0.6, *col, a * 0.7)
                g.add_color_stop_rgba(1, *col, 0.0)
                c.arc(0, 0, 1, 0, 2 * math.pi); c.set_source(g); c.fill()
                c.restore()
        # không phủ lên trời: xóa phần trên chân trời
        c.set_operator(cairo.OPERATOR_CLEAR)
        c.rectangle(0, 0, 2 * W, hz); c.fill()
        s.flush()
        _box_blur(s, 2)
        return s, q

    def _rays(self):
        W0, H0, L = self.W, self.H, self.L
        q = 0.25
        W, H = int(W0 * q) + 1, int(H0 * q) + 1
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        ox = -0.15 * W if L.side < 0 else 1.15 * W
        oy = -0.35 * H
        rng = random.Random(7)
        for i in range(4):
            ang = math.radians((38 + i * 10 + rng.uniform(-3, 3)) if L.side < 0 else (142 - i * 10 + rng.uniform(-3, 3)))
            wdt = math.radians(rng.uniform(2.5, 4.5))
            ln = 2.2 * max(W, H)
            g = cairo.RadialGradient(ox, oy, 0, ox, oy, ln * 0.6)
            g.add_color_stop_rgba(0, *L.key, 0.0)
            g.add_color_stop_rgba(0.3, *L.key, 0.05 + 0.03 * rng.random())
            g.add_color_stop_rgba(1, *L.key, 0.0)
            c.move_to(ox, oy)
            c.line_to(ox + ln * math.cos(ang - wdt), oy + ln * math.sin(ang - wdt))
            c.line_to(ox + ln * math.cos(ang + wdt), oy + ln * math.sin(ang + wdt))
            c.close_path(); c.set_source(g); c.fill()
        s.flush()
        _box_blur(s, 3)
        big = cairo.ImageSurface(cairo.FORMAT_ARGB32, W0, H0)
        bc = cairo.Context(big)
        bc.scale(1 / q, 1 / q)
        bc.set_source_surface(s, 0, 0); bc.get_source().set_filter(cairo.FILTER_BILINEAR); bc.paint()
        big.flush()
        return big

    def _practical(self):
        W, H, L = self.W, self.H, self.L
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        x = W * (0.82 if L.side > 0 else 0.18)
        g = cairo.RadialGradient(x, H * 0.55, 0, x, H * 0.55, H * 0.75)
        g.add_color_stop_rgba(0, 1.0, 0.62, 0.28, 0.20)
        g.add_color_stop_rgba(1, 1.0, 0.62, 0.28, 0.0)
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
        s.flush()
        return s

    def apply(self, ctx, t, strength=1.0, clouds=True):
        if self.clouds is not None and clouds:
            surf, q = self.clouds
            w = surf.get_width() / 2.0
            off = (t / self.CLOUD_PERIOD) % 1.0 * w
            ctx.save()
            ctx.scale(1 / q, 1 / q)
            ctx.set_source_surface(surf, off - w, 0)
            ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
            ctx.rectangle(0, 0, w, surf.get_height())
            ctx.clip()
            ctx.paint_with_alpha(strength)
            ctx.restore()
        if self.tone is not None:
            ctx.save()
            ctx.set_operator(cairo.OPERATOR_OVERLAY)
            ctx.set_source_surface(self.tone, 0, 0)
            ctx.paint_with_alpha(clamp(0.9 * strength, 0, 1))
            ctx.restore()
        if self.rays is not None:
            ctx.save()
            ctx.set_operator(cairo.OPERATOR_SCREEN)
            ctx.set_source_surface(self.rays, 0, 0)
            ctx.paint_with_alpha(clamp((0.75 + 0.25 * math.sin(t * 0.21)) * strength, 0, 1))
            ctx.restore()
        if self.glow is not None:
            ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
            ctx.set_source_surface(self.glow, 0, 0)
            ctx.paint_with_alpha(0.85 + 0.15 * math.sin(t * 7.3) * math.sin(t * 3.1))
            ctx.restore()
        ctx.set_source_surface(self.surf, 0, 0)
        ctx.paint_with_alpha(strength)
        lv = getattr(self, "lift_v", 0.5)
        if lv > 0.5:
            # nội cảnh tối (inlift-1): OVERLAY xám — vùng tối ×2v, vùng sáng nén về trắng, không cháy
            ctx.save()
            ctx.set_operator(cairo.OPERATOR_OVERLAY)
            ctx.set_source_rgb(lv, lv, lv)
            ctx.paint_with_alpha(strength)
            ctx.restore()
        if getattr(self, "moonlift", False):
            # phơi sáng thêm (color dodge xám = nhân ~1/(1−g)): đen giữ đen, trăng/nước/người sáng ra
            ctx.save()
            ctx.set_operator(cairo.OPERATOR_COLOR_DODGE)
            ctx.set_source_rgb(*self.MOON_GAIN)
            ctx.paint_with_alpha(strength)
            ctx.restore()
