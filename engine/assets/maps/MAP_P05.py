# -*- coding: utf-8 -*-
"""MAP_P05 — sơ đồ hành chính khái quát Giao Châu năm 248 cho phim P05 (mã tạm, chờ mã chính thức trong Excel).

Theo P05: Giao Châu thuộc phạm vi cai quản của nhà Đông Ngô; năm 248 cuộc nổi dậy ở Giao Chỉ, Cửu Chân
(Tam quốc chí, truyện Lục Dận); truyền thống Việt gắn Bà Triệu với núi Nưa, núi Tùng, vùng Thanh Hóa ngày nay.
Không vẽ ranh giới (beat P05-S01: "không ranh tuyệt đối") — các vùng chỉ là quầng mờ và tên chữ.
Không mũi tên, không đường hành quân, không quân số.

Dùng:
  m = engine.assets.load("maps", "MAP_P05")
  m.draw(ctx, W, H, t, preset="giao_chau", a=1.0, progress=p)   # p 0→1 trong nhịp 108–144 s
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

META = {"id": "MAP_P05", "ten": "Sơ đồ khái quát Giao Châu năm 248 cho P05 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["giao_chau"],
        "scene_presets": {"P05-S01": "giao_chau"},
        "scene_windows": {"P05-S01": [[108, 144]]}}

_p = K.proj(101.0, 110.6, 18.3, 23.3)


def draw(ctx, W, H, t=0.0, preset="giao_chau", a=1.0, progress=1.0):
    K.frame(ctx, W, H, a, lambda c, w, h: _giao_chau(c, w, h, t, progress))


def _giao_chau(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    kt = r(0.04, 0.14)
    K.sea(ctx, W, H, k=kt)
    K.waves(ctx, W, H, t, (0.62, 0.62, 0.93, 0.86), n=12, k=kt)
    K.land(ctx, W, H, [K.P(_p, K.COAST), K.P(_p, K.HAINAN)], k=kt)
    K.mountains(ctx, W, H, [_p(102.4, 21.9), _p(103.1, 22.4), _p(103.6, 21.4), _p(104.2, 22.6),
                            _p(102.9, 20.6), _p(103.8, 20.3), _p(107.4, 22.2), _p(108.3, 22.6)], k=r(0.10, 0.12))
    K.river(ctx, W, H, K.P(_p, K.HONG), 0.010, k=r(0.12, 0.14), t=t)
    K.river(ctx, W, H, K.P(_p, K.MA), 0.008, k=r(0.14, 0.14), t=t)
    K.region(ctx, W, H, "Đông Ngô", _p(108.9, 22.3), 0.044, k=r(0.22))
    K.text(ctx, W, H, "(phương bắc)", _p(108.9, 22.0), 0.026, k=r(0.24), bold=False, italic=True,
           rgb=K.INK_SOFT)
    # Giao Châu: tên lớn, không ranh giới
    K.region(ctx, W, H, "Giao Châu", _p(104.15, 21.85), 0.050, k=r(0.30), rgb=K.INK)
    K.text(ctx, W, H, "thuộc quyền nhà Đông Ngô", _p(104.15, 21.52), 0.026, k=r(0.33), bold=False,
           italic=True, rgb=K.INK_SOFT)
    hl = r(0.84, 0.10)
    K.glow(ctx, W, H, _p(105.85, 21.0), 0.12, k=r(0.40))
    K.dot(ctx, W, H, _p(105.85, 21.03), k=r(0.40), r=0.006)
    K.text(ctx, W, H, "Giao Chỉ", _p(106.75, 21.25), 0.036, k=r(0.42))
    K.glow(ctx, W, H, _p(105.55, 19.95), 0.12, k=r(0.50) * (1 + 0.6 * hl))
    K.text(ctx, W, H, "Cửu Chân", _p(104.55, 19.55), 0.036, k=r(0.52))
    K.mountains(ctx, W, H, [_p(105.30, 20.02), _p(105.62, 19.92)], k=r(0.62), s=0.8)
    K.text(ctx, W, H, "núi Nưa, núi Tùng", _p(106.75, 19.62), 0.028, k=r(0.64), rgb=K.HL if hl > 0 else K.INK)
    K.text(ctx, W, H, "(vùng Thanh Hóa ngày nay)", _p(106.75, 19.32), 0.024, k=r(0.66), bold=False,
           italic=True, rgb=K.INK_SOFT)
    K.leader(ctx, W, H, _p(105.80, 19.80), _p(106.25, 19.68), k=r(0.64))
    K.region(ctx, W, H, "Biển", _p(107.5, 20.05), 0.040, k=r(0.20))
    kc = r(0.74)
    K.card(ctx, W, H, (0.775, 0.70, 0.17, 0.12), k=kc)
    K.card_text(ctx, W, H, (0.775, 0.70, 0.17, 0.12), [("Năm 248", 0.050, True, False, K.INK)], k=kc)
    K.title(ctx, W, H, "Giao Châu thời Đông Ngô – sơ đồ khái quát", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Không vẽ ranh giới: tên vùng chỉ để định hướng",
           extra_k=r(0.88))


_PRESETS = {"giao_chau": _giao_chau}
