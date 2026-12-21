# -*- coding: utf-8 -*-
"""GFX_TL_P12 — trục "937 → 938" cho phim P12 (mã tạm, chờ mã chính thức trong Excel).

P12-S10, nhịp "Từ 937 tới 938 trên trục thời gian" (2300–2340 s). Chuỗi theo lời dẫn P12-S10: Dương Đình Nghệ mất
năm 937, Kiều Công Tiễn cầu viện, Ngô Quyền giành quyền tại Đại La, Nam Hán đưa lực lượng tới; năm 938 Bạch Đằng.
Hai việc giữa không có ngày tháng trong nguồn kịch bản nên vẽ chấm rỗng, không ghi năm.
Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P12")
  g.draw(ctx, W, H, t, preset='S10', a=1.0, progress=p)   # progress 0→1: dải, trục, từng mốc, mốc chính, chú thích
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

META = {"id": "GFX_TL_P12", "ten": "Trục 937 – 938 cho P12 (mã tạm)", "kind": "graphic",
        "provisional": True, "presets": ["S10"],
        "scene_presets": {"P12-S10": "S10"},
        "scene_windows": {"P12-S10": [[2300, 2340, "S10"]]}}

PRESETS = {
    "S10": dict(style="toi", events=[
        dict(y="937", label="Dương Đình Nghệ mất"),
        dict(y=None, label="Kiều Công Tiễn cầu viện", side="down"),
        dict(y=None, label="Ngô Quyền giành quyền tại Đại La", side="up"),
        dict(y="938", label="Nam Hán đưa lực lượng tới – Bạch Đằng", state="hl", side="down"),
    ], note="Chấm rỗng: việc nối tiếp theo lời dẫn, chưa rõ ngày tháng"),
}


def draw(ctx, W, H, t=0.0, preset='S10', a=1.0, progress=1.0):
    K.render(ctx, W, H, PRESETS.get(preset, PRESETS['S10']), t=t, a=a, progress=progress)
