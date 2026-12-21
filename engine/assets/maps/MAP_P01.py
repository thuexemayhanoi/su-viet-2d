# -*- coding: utf-8 -*-
"""MAP_P01 — họa đồ lịch sử khái quát Âu Lạc và Nam Việt cho phim P01 (mã tạm, chờ mã chính thức trong Excel).

Theo beat P01-S05 (552–600 s): "họa đồ lịch sử khái quát tên Âu Lạc và Nam Việt tách riêng, không vẽ biên giới
chính xác", rồi "nhịp hình dừng ở chữ niên đại còn tranh luận". Chỉ có tên Cổ Loa, Âu Lạc, Nam Việt; khoảng
niên đại 208–179 TCN là mốc ước lệ ghi trong historical_limits của P01, luôn kèm chữ "còn tranh luận".
Không vẽ biên giới, không mũi tên, không vị trí giao tranh. Không chứa chi tiết truyền thuyết (nỏ thần, Rùa vàng).
Lưu ý: hàng ASSET_GAP ghi P01-S02 là do bắt nhầm cụm "không quay thành sơ đồ xây" (câu phủ định).

Dùng:
  m = engine.assets.load("maps", "MAP_P01")
  m.draw(ctx, W, H, t, preset="au_lac_nam_viet", a=1.0, progress=p)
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

META = {"id": "MAP_P01", "ten": "Họa đồ khái quát Âu Lạc – Nam Việt cho P01 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["au_lac_nam_viet"],
        "scene_presets": {"P01-S05": "au_lac_nam_viet"},
        "scene_windows": {"P01-S05": [[552, 600]]}}

_p = K.proj(101.5, 115.2, 17.3, 24.4)


def draw(ctx, W, H, t=0.0, preset="au_lac_nam_viet", a=1.0, progress=1.0):
    K.frame(ctx, W, H, a, lambda c, w, h: _au_lac(c, w, h, t, progress))


def _au_lac(ctx, W, H, t, pr):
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
    # Âu Lạc và Nam Việt: hai tên tách riêng, mỗi tên một quầng mờ, không có đường ranh
    K.glow(ctx, W, H, _p(105.6, 21.2), 0.17, k=r(0.30), rgb=(0.55, 0.42, 0.20))
    K.region(ctx, W, H, "Âu Lạc", _p(104.75, 21.95), 0.050, k=r(0.32), rgb=K.INK)
    K.dot(ctx, W, H, _p(105.87, 21.12), k=r(0.22), r=0.009)
    K.text(ctx, W, H, "Cổ Loa", _p(106.85, 21.30), 0.030, k=r(0.22))
    K.glow(ctx, W, H, _p(111.6, 22.75), 0.17, k=r(0.46), rgb=(0.55, 0.42, 0.20))
    K.region(ctx, W, H, "Nam Việt", _p(111.6, 22.75), 0.050, k=r(0.48), rgb=K.INK)
    K.region(ctx, W, H, "Biển", _p(112.0, 19.2), 0.040, k=r(0.20))
    kc = r(0.64)
    hl = r(0.84, 0.10)
    box = (0.035, 0.665, 0.33, 0.165)
    K.card(ctx, W, H, box, k=kc, edge=K.HL if hl > 0 else K.INK_SOFT)
    K.card_text(ctx, W, H, box, [("khoảng 208–179 TCN", 0.040, True, False, K.INK),
                                 ("niên đại ước lệ, còn tranh luận", 0.030, False, True,
                                  K.HL if hl > 0 else K.INK_SOFT)], k=kc)
    K.title(ctx, W, H, "Âu Lạc và Nam Việt – họa đồ khái quát", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Không vẽ biên giới; tên vùng chỉ để định hướng", extra_k=r(0.56))


_PRESETS = {"au_lac_nam_viet": _au_lac}
