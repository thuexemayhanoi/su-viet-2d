# -*- coding: utf-8 -*-
"""MAP_P04 — sơ đồ hành chính khái quát và nhãn địa danh tranh luận cho phim P04 (mã tạm, chờ mã chính thức).

Preset:
- "hanh_chinh" (P04-S02, 288–324 s): "tấm bản đồ hành chính khái quát không có mũi tên" — Đông Hán ở phương
  bắc, Giao Châu, vùng Mê Linh, Cửu Chân; mốc năm 42–43 theo context P04. Không đường hành quân.
- "dia_danh" (P04-S03, 504–540 s): "bản đồ hiện đại chỉ hiện nhãn địa danh tranh luận, không đặt ghim" — nền địa
  hình ngày nay, Lãng Bạc và Cấm Khê đặt trong khung riêng với chữ "vị trí hiện nay còn tranh luận", không chấm,
  không ghim, không gắn vào điểm nào trên nền.

Dùng:
  m = engine.assets.load("maps", "MAP_P04")
  m.draw(ctx, W, H, t, preset="hanh_chinh"|"dia_danh", a=1.0, progress=p)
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

META = {"id": "MAP_P04", "ten": "Sơ đồ khái quát Giao Châu 42–43 và địa danh tranh luận cho P04 (mã tạm)",
        "kind": "map", "provisional": True, "presets": ["hanh_chinh", "dia_danh"],
        "scene_presets": {"P04-S02": "hanh_chinh", "P04-S03": "dia_danh"},
        "scene_windows": {"P04-S02": [[288, 324]], "P04-S03": [[504, 540]]}}

_p = K.proj(101.0, 110.6, 18.3, 23.3)


def draw(ctx, W, H, t=0.0, preset="hanh_chinh", a=1.0, progress=1.0):
    fn = _PRESETS.get(preset, _hanh_chinh)
    K.frame(ctx, W, H, a, lambda c, w, h: fn(c, w, h, t, progress))


def _terrain(ctx, W, H, t, r):
    kt = r(0.04, 0.14)
    K.sea(ctx, W, H, k=kt)
    K.waves(ctx, W, H, t, (0.62, 0.62, 0.93, 0.86), n=12, k=kt)
    K.land(ctx, W, H, [K.P(_p, K.COAST), K.P(_p, K.HAINAN)], k=kt)
    K.mountains(ctx, W, H, [_p(102.4, 21.9), _p(103.1, 22.4), _p(103.6, 21.4), _p(104.2, 22.6),
                            _p(102.9, 20.6), _p(103.8, 20.3), _p(107.4, 22.2), _p(108.3, 22.6)], k=r(0.10, 0.12))
    K.river(ctx, W, H, K.P(_p, K.HONG), 0.010, k=r(0.12, 0.14), t=t)
    K.river(ctx, W, H, K.P(_p, K.MA), 0.008, k=r(0.14, 0.14), t=t)


def _hanh_chinh(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    _terrain(ctx, W, H, t, r)
    K.region(ctx, W, H, "Đông Hán", _p(108.9, 22.3), 0.046, k=r(0.24), rgb=K.INK)
    K.text(ctx, W, H, "(phương bắc)", _p(108.9, 22.0), 0.026, k=r(0.26), bold=False, italic=True, rgb=K.INK_SOFT)
    K.region(ctx, W, H, "Giao Châu", _p(104.15, 21.85), 0.050, k=r(0.34), rgb=K.INK)
    hl = r(0.82, 0.10)
    K.glow(ctx, W, H, _p(105.7, 21.15), 0.10, k=r(0.46) * (1 + 0.5 * hl))
    K.text(ctx, W, H, "Mê Linh", _p(106.55, 21.45), 0.034, k=r(0.48), rgb=K.HL if hl > 0 else K.INK)
    K.text(ctx, W, H, "(vùng)", _p(106.55, 21.18), 0.024, k=r(0.50), bold=False, italic=True, rgb=K.INK_SOFT)
    K.glow(ctx, W, H, _p(105.55, 19.95), 0.11, k=r(0.58))
    K.text(ctx, W, H, "Cửu Chân", _p(104.55, 19.65), 0.034, k=r(0.60))
    K.region(ctx, W, H, "Biển", _p(107.5, 20.05), 0.040, k=r(0.20))
    kc = r(0.68)
    box = (0.765, 0.70, 0.19, 0.12)
    K.card(ctx, W, H, box, k=kc)
    K.card_text(ctx, W, H, box, [("Năm 42–43", 0.044, True, False, K.INK)], k=kc)
    K.title(ctx, W, H, "Đông Hán và Giao Châu – sơ đồ hành chính khái quát", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Không mũi tên: nguồn không cho biết từng chặng hành quân",
           extra_k=r(0.86))


def _dia_danh(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    _terrain(ctx, W, H, t, r)
    K.text(ctx, W, H, "nền địa hình ngày nay", (0.30, 0.20), 0.026, k=r(0.18), bold=False, italic=True,
           rgb=K.INK_SOFT)
    # khung riêng cho hai tên, không nối vào điểm nào trên nền
    kb = r(0.26)
    box = (0.585, 0.165, 0.37, 0.42)
    K.card(ctx, W, H, box, k=kb, dash=True)
    K.text(ctx, W, H, "Địa danh trong sử, vị trí còn tranh luận", (0.77, 0.225), 0.024, k=kb, bold=False,
           italic=True, rgb=K.INK_SOFT, halo=False)
    for i, (name, p0) in enumerate((("Lãng Bạc", 0.36), ("Cấm Khê", 0.52))):
        y = 0.315 + i * 0.13
        k = r(p0)
        K.qmark(ctx, W, H, (0.645, y - 0.012), 0.030, k=k)
        K.text(ctx, W, H, name, (0.69, y), 0.044, k=k, align="l", halo=False)
        K.text(ctx, W, H, "vị trí chưa xác định", (0.69, y + 0.045), 0.024, k=r(p0 + 0.06), bold=False,
               italic=True, rgb=K.DOT, align="l", halo=False)
    K.tag(ctx, W, H, "không đặt ghim", (0.77, 0.555), k=r(0.70), size=0.026)
    K.title(ctx, W, H, "Lãng Bạc, Cấm Khê – địa danh còn tranh luận", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Nhãn tên đặt ngoài bản đồ: chưa đồng nhất được với nơi nào hiện nay",
           extra_k=r(0.84))


_PRESETS = {"hanh_chinh": _hanh_chinh, "dia_danh": _dia_danh}
