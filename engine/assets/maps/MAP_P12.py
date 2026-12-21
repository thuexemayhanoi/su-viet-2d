# -*- coding: utf-8 -*-
"""MAP_P12 — bờ bãi sông Bạch Đằng ước lệ nhìn từ cao, và sơ đồ khu vực năm 938, cho phim P12 (mã tạm).

Preset:
- "bo_bai"   (P12-S04, 720–760 s): "bờ bãi ước lệ từ cao, không chỉ vị trí trận". Lòng sông, bãi ven sông, biển;
  nước trôi nhẹ theo t. KHÔNG có bãi cọc, không thuyền, không vị trí trận, không giờ nước (historical_limits P12).
  Lời dẫn P12-S03: bờ bãi và lòng sông thay đổi qua bồi lắng, xói mòn — hình không phải hiện trạng năm 938.
- "khu_vuc"  (không gắn cảnh sẵn): Tĩnh Hải quân, Đại La, Bạch Đằng, Nam Hán, năm 938 — khái quát, không đường tiến.
Nhịp 880–920 s của P12-S04 ghi "không sơ đồ" nên chỉ dùng nhịp 720–760 s.

Dùng:
  m = engine.assets.load("maps", "MAP_P12")
  m.draw(ctx, W, H, t, preset="bo_bai"|"khu_vuc", a=1.0, progress=p)
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""
import importlib.util
import os
import sys


def _kit():
    name = "_asset_kit_bando_giaycu"
    mod = sys.modules.get(name)
    if mod is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bando_giaycu.py")
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return mod


K = _kit()

META = {"id": "MAP_P12", "ten": "Bờ bãi Bạch Đằng ước lệ và sơ đồ khu vực 938 cho P12 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["bo_bai", "khu_vuc"],
        "scene_presets": {"P12-S04": "bo_bai"},
        "scene_windows": {"P12-S04": [[720, 760]]}}

_p = K.proj(101.5, 115.2, 17.3, 24.4)
_CENTER = [(0.22, -0.06), (0.27, 0.14), (0.38, 0.30), (0.52, 0.42), (0.57, 0.58), (0.63, 0.74), (0.70, 0.92),
           (0.74, 1.10)]


def draw(ctx, W, H, t=0.0, preset="bo_bai", a=1.0, progress=1.0):
    fn = _PRESETS.get(preset, _bo_bai)
    K.frame(ctx, W, H, a, lambda c, w, h: fn(c, w, h, t, progress))


def _bo_bai(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    kt = r(0.04, 0.14)
    K.land(ctx, W, H, [[(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)]], k=kt)
    mid = K.estuary(ctx, W, H, t, _CENTER, k=r(0.16, 0.12), w0=0.035, w1=0.11)
    K.sea_edge(ctx, W, H, t, 0.86, k=kt)
    K.reeds(ctx, W, H, t, mid, k=r(0.26, 0.12), w0=0.035, w1=0.11)
    K.text(ctx, W, H, "Sông Bạch Đằng", (0.70, 0.36), 0.040, k=r(0.34))
    K.region(ctx, W, H, "Biển", (0.10, 0.915), 0.040, k=r(0.40))
    kl = r(0.50)
    K.leader(ctx, W, H, (0.165, 0.505), (0.40, 0.455), k=kl)
    K.text(ctx, W, H, "bãi ven sông", (0.155, 0.545), 0.030, k=kl, align="c")
    K.text(ctx, W, H, "(ước lệ)", (0.155, 0.585), 0.025, k=kl, bold=False, italic=True, rgb=K.INK_SOFT)
    K.tag(ctx, W, H, "không chỉ vị trí trận", (0.80, 0.50), k=r(0.66), size=0.028)
    K.title(ctx, W, H, "Bạch Đằng – bờ bãi ước lệ nhìn từ cao", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Bờ bãi đổi theo bồi lắng, xói mòn: hình không phải hiện trạng năm 938",
           extra_k=r(0.80))


def _khu_vuc(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    kt = r(0.04, 0.14)
    K.sea(ctx, W, H, k=kt)
    K.waves(ctx, W, H, t, (0.55, 0.62, 0.95, 0.84), n=14, k=kt)
    K.land(ctx, W, H, [K.P(_p, K.COAST), K.P(_p, K.HAINAN)], k=kt)
    K.mountains(ctx, W, H, [_p(103.2, 22.3), _p(104.0, 23.0), _p(107.6, 22.55), _p(108.6, 22.85),
                            _p(109.6, 22.45), _p(104.6, 20.2), _p(105.0, 19.4), _p(103.4, 21.0)], k=r(0.10, 0.12))
    K.river(ctx, W, H, K.P(_p, K.HONG), 0.010, k=r(0.12, 0.14), t=t)
    K.river(ctx, W, H, K.P(_p, K.BACH_DANG), 0.008, k=r(0.14, 0.10), t=t)
    K.region(ctx, W, H, "Tĩnh Hải quân", _p(103.9, 22.75), 0.044, k=r(0.24), rgb=K.INK)
    K.dot(ctx, W, H, _p(105.84, 21.02), k=r(0.34), r=0.009)
    K.text(ctx, W, H, "Đại La", _p(105.0, 20.95), 0.032, k=r(0.34))
    K.region(ctx, W, H, "Nam Hán", _p(111.9, 22.55), 0.048, k=r(0.44), rgb=K.INK)
    hl = r(0.82, 0.10)
    K.leader(ctx, W, H, _p(107.6, 20.45), _p(106.86, 20.8), k=r(0.54))
    K.text(ctx, W, H, "Bạch Đằng", _p(108.2, 20.25), 0.034, k=r(0.54), rgb=K.HL if hl > 0 else K.INK)
    K.region(ctx, W, H, "Biển", _p(112.0, 19.2), 0.040, k=r(0.20))
    kc = r(0.66)
    box = (0.035, 0.68, 0.20, 0.12)
    K.card(ctx, W, H, box, k=kc)
    K.card_text(ctx, W, H, box, [("Năm 938", 0.046, True, False, K.INK)], k=kc)
    K.title(ctx, W, H, "Tĩnh Hải quân và Nam Hán – sơ đồ khái quát", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Không vẽ đường tiến, không vị trí trận", extra_k=r(0.88))


_PRESETS = {"bo_bai": _bo_bai, "khu_vuc": _khu_vuc}
