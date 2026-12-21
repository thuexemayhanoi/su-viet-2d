# -*- coding: utf-8 -*-
"""GFX_TL_P09 — trục năm cuối thời Đường, khoảng 905 cho phim P09 (mã tạm, chờ mã chính thức trong Excel).

P09-S01, nhịp "Dòng thời gian cuối Đường, 905" (0–36 s). Năm theo lời dẫn/context P09: khoảng 905 Khúc Thừa Dụ nắm
quyền cai quản Tống Bình; khoảng 906 nhà Đường công nhận chức Tiết độ sứ (P09-S03); 907 Khúc Hạo kế nghiệp.
Không viết "độc lập" hay "quốc hiệu" (historical_limits P09). Mốc 923/930 có dị bản nên không đưa vào.
Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P09")
  g.draw(ctx, W, H, t, preset='S01', a=1.0, progress=p)   # progress 0→1: dải, trục, từng mốc, mốc chính, chú thích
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

META = {"id": "GFX_TL_P09", "ten": "Trục năm cuối thời Đường – khoảng 905 cho P09 (mã tạm)", "kind": "graphic",
        "provisional": True, "presets": ["S01"],
        "scene_presets": {"P09-S01": "S01"},
        "scene_windows": {"P09-S01": [[0, 36, "S01"]]}}

PRESETS = {
    "S01": dict(style="toi", events=[
        dict(y="905", pre="khoảng", label="Khúc Thừa Dụ nắm quyền cai quản Tống Bình", state="hl"),
        dict(y="906", pre="khoảng", label="Nhà Đường công nhận chức Tiết độ sứ"),
        dict(y="907", label="Khúc Hạo kế nghiệp", state="dim"),
    ], bands=[(0, 2, "Cuối thời Đường")],
        note="Tự chủ dưới chức Tiết độ sứ – chưa phải một quốc hiệu mới"),
}


def draw(ctx, W, H, t=0.0, preset='S01', a=1.0, progress=1.0):
    K.render(ctx, W, H, PRESETS.get(preset, PRESETS['S01']), t=t, a=a, progress=progress)
