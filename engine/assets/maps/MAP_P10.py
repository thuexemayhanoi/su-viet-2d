# -*- coding: utf-8 -*-
"""MAP_P10 — sơ đồ khái quát Ái Châu – Đại La cho phim P10 (mã tạm, chờ mã chính thức trong Excel).

Theo P10: sau khi Nam Hán chiếm Đại La, Dương Đình Nghệ tập hợp lực lượng ở Ái Châu ("vùng Thanh Hóa ngày nay");
năm 931 khôi phục quyền tự chủ. Chỉ có tên Nam Hán, Đại La, Ái Châu và mốc 931; không đường tiến quân, không quân số.

Lưu ý: hai cảnh ASSET_GAP ghi cho mã này (P10-S03 "không sơ đồ quân", P10-S07 "không bản đồ") là câu phủ định,
nên scene_presets để trống; "suggested_scenes" chỉ là gợi ý (P10-S01, nhịp 36–72 s "Tên Dương Đình Nghệ và Ái Châu").

Dùng:
  m = engine.assets.load("maps", "MAP_P10")
  m.draw(ctx, W, H, t, preset="ai_chau_dai_la", a=1.0, progress=p)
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

META = {"id": "MAP_P10", "ten": "Sơ đồ khái quát Ái Châu – Đại La cho P10 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["ai_chau_dai_la"],
        "scene_presets": {},
        "suggested_scenes": {"P10-S01": "ai_chau_dai_la"},
        "scene_windows": {}}

_p = K.proj(101.0, 110.6, 18.3, 23.3)


def draw(ctx, W, H, t=0.0, preset="ai_chau_dai_la", a=1.0, progress=1.0):
    K.frame(ctx, W, H, a, lambda c, w, h: _ai_chau(c, w, h, t, progress))


def _ai_chau(ctx, W, H, t, pr):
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
    K.region(ctx, W, H, "Nam Hán", _p(108.9, 22.3), 0.046, k=r(0.24), rgb=K.INK)
    K.text(ctx, W, H, "(phương bắc)", _p(108.9, 22.0), 0.026, k=r(0.26), bold=False, italic=True, rgb=K.INK_SOFT)
    hl = r(0.84, 0.10)
    K.dot(ctx, W, H, _p(105.84, 21.02), k=r(0.34), r=0.010, t=t if hl > 0 else None)
    K.text(ctx, W, H, "Đại La", _p(106.75, 21.22), 0.036, k=r(0.34), rgb=K.HL if hl > 0 else K.INK)
    K.glow(ctx, W, H, _p(105.55, 19.95), 0.12, k=r(0.46))
    K.text(ctx, W, H, "Ái Châu", _p(104.45, 20.05), 0.038, k=r(0.48))
    K.text(ctx, W, H, "(vùng Thanh Hóa ngày nay)", _p(104.45, 19.75), 0.025, k=r(0.52), bold=False, italic=True,
           rgb=K.INK_SOFT)
    K.region(ctx, W, H, "Biển", _p(107.5, 20.05), 0.040, k=r(0.20))
    kc = r(0.66)
    box = (0.70, 0.68, 0.265, 0.15)
    K.card(ctx, W, H, box, k=kc)
    K.card_text(ctx, W, H, box, [("Năm 931", 0.044, True, False, K.INK),
                                 ("khôi phục quyền tự chủ", 0.027, False, True, K.INK_SOFT)], k=kc)
    K.title(ctx, W, H, "Ái Châu và Đại La – sơ đồ khái quát", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Không vẽ đường tiến quân", extra_k=r(0.88))


_PRESETS = {"ai_chau_dai_la": _ai_chau}
