# -*- coding: utf-8 -*-
"""MAP_P11 — sơ đồ khu vực Hoa Nam và Đại La cho phim P11 (mã tạm, chờ mã chính thức trong Excel).

Theo beat P11-S05 (828–864 s): "bản đồ khu vực Hoa Nam và Đại La khái quát không đường tiến". Tên dùng: Hoa Nam,
Nam Hán, Giao Châu, Đại La, Ái Châu (context P11: Ngô Quyền từ Ái Châu khôi phục chính quyền tại Đại La).
Không vẽ Quảng Châu hay kinh đô Nam Hán (lời dẫn P11 không nêu), không đường tiến, không quân số.
P11-S07 trong ASSET_GAP là câu phủ định ("không bản đồ công thành") nên không gắn.

Dùng:
  m = engine.assets.load("maps", "MAP_P11")
  m.draw(ctx, W, H, t, preset="hoa_nam", a=1.0, progress=p)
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

META = {"id": "MAP_P11", "ten": "Sơ đồ khu vực Hoa Nam – Đại La cho P11 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["hoa_nam"],
        "scene_presets": {"P11-S05": "hoa_nam"},
        "scene_windows": {"P11-S05": [[828, 864]]}}

_p = K.proj(101.5, 115.2, 17.3, 24.4)


def draw(ctx, W, H, t=0.0, preset="hoa_nam", a=1.0, progress=1.0):
    K.frame(ctx, W, H, a, lambda c, w, h: _hoa_nam(c, w, h, t, progress))


def _hoa_nam(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    kt = r(0.04, 0.14)
    K.sea(ctx, W, H, k=kt)
    K.waves(ctx, W, H, t, (0.55, 0.62, 0.95, 0.84), n=14, k=kt)
    K.land(ctx, W, H, [K.P(_p, K.COAST), K.P(_p, K.HAINAN)], k=kt)
    K.mountains(ctx, W, H, [_p(103.2, 22.3), _p(104.0, 23.0), _p(107.6, 22.55), _p(108.6, 22.85),
                            _p(109.6, 22.45), _p(104.6, 20.2), _p(105.0, 19.4), _p(103.4, 21.0)], k=r(0.10, 0.12))
    K.river(ctx, W, H, K.P(_p, K.HONG), 0.010, k=r(0.12, 0.14), t=t)
    K.river(ctx, W, H, K.P(_p, K.CHAU_GIANG), 0.010, k=r(0.14, 0.14), t=t)
    K.region(ctx, W, H, "HOA NAM", _p(108.9, 23.05), 0.040, k=r(0.22), spacing=0.02)
    K.glow(ctx, W, H, _p(111.8, 22.65), 0.15, k=r(0.32), rgb=(0.55, 0.42, 0.20))
    K.region(ctx, W, H, "Nam Hán", _p(111.9, 22.55), 0.048, k=r(0.34), rgb=K.INK)
    K.region(ctx, W, H, "Giao Châu", _p(104.2, 22.35), 0.046, k=r(0.44), rgb=K.INK)
    hl = r(0.82, 0.10)
    K.dot(ctx, W, H, _p(105.84, 21.02), k=r(0.52), r=0.010, t=t if hl > 0 else None)
    K.text(ctx, W, H, "Đại La", _p(106.85, 21.25), 0.038, k=r(0.52), rgb=K.HL if hl > 0 else K.INK)
    K.glow(ctx, W, H, _p(105.55, 19.95), 0.09, k=r(0.62))
    K.text(ctx, W, H, "Ái Châu", _p(104.4, 19.75), 0.032, k=r(0.64))
    K.region(ctx, W, H, "Biển", _p(112.0, 19.2), 0.040, k=r(0.20))
    K.title(ctx, W, H, "Nam Hán và Đại La – sơ đồ khu vực khái quát", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Không vẽ đường tiến; tên vùng chỉ để định hướng", extra_k=r(0.88))


_PRESETS = {"hoa_nam": _hoa_nam}
