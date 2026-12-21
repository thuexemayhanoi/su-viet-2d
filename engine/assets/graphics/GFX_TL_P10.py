# -*- coding: utf-8 -*-
"""GFX_TL_P10 — trục năm 905 → 937 cho phim P10 (mã tạm, chờ mã chính thức trong Excel).

P10-S11, nhịp "Dòng thời gian 905, 907, 917, 931, 937" (2220–2256 s). Nhãn theo lời dẫn P10-S11: Khúc Thừa Dụ,
Khúc Hạo (cải cách), Khúc Thừa Mỹ (bị Nam Hán bắt), Dương Đình Nghệ khôi phục quyền cai quản năm 931, mất năm 937
(viết "mất", không tả cái chết). Mốc cách đều, không theo tỉ lệ.
Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P10")
  g.draw(ctx, W, H, t, preset='S11', a=1.0, progress=p)   # progress 0→1: dải, trục, từng mốc, mốc chính, chú thích
Nguồn: vẽ bằng code trong repo (bộ vẽ chung _trucnam_giaycu.py), không dùng ảnh.
"""
import importlib.util
import os
import sys


def _kit():
    name = "_asset_kit_trucnam_giaycu"
    mod = sys.modules.get(name)
    if mod is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_trucnam_giaycu.py")
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return mod


K = _kit()

META = {"id": "GFX_TL_P10", "ten": "Trục năm 905 – 937 cho P10 (mã tạm)", "kind": "graphic",
        "provisional": True, "presets": ["S11"],
        "scene_presets": {"P10-S11": "S11"},
        "scene_windows": {"P10-S11": [[2220, 2256, "S11"]]}}

PRESETS = {
    "S11": dict(style="toi", events=[
        dict(y="905", label="Khúc Thừa Dụ"),
        dict(y="907", label="Khúc Hạo – cải cách"),
        dict(y="917", label="Khúc Thừa Mỹ"),
        dict(y="931", label="Dương Đình Nghệ khôi phục quyền cai quản", state="hl"),
        dict(y="937", label="Dương Đình Nghệ mất – Kiều Công Tiễn đoạt quyền"),
    ], bands=[(0, 2, "Họ Khúc")],
        note="Mốc đặt cách đều, không theo tỉ lệ – dẫn tới biến cố Bạch Đằng năm 938"),
}


def draw(ctx, W, H, t=0.0, preset='S11', a=1.0, progress=1.0):
    K.render(ctx, W, H, PRESETS.get(preset, PRESETS['S11']), t=t, a=a, progress=progress)
