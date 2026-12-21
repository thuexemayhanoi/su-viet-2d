# -*- coding: utf-8 -*-
"""GFX_TL_P07 — trục năm 544 → khoảng 550 cho phim P07 / trận T13 (mã tạm, chờ mã chính thức trong Excel).

Dùng ở T13-S12, nhịp "Mốc năm 550 hiện" (680–700 s; cửa sổ gợi ý 680–720 s), nền dải tối phủ lên cảnh.
Năm lấy từ lời dẫn và context P07/T13: 544 Vạn Xuân lập; nhà Lương phản công từ 545; Dạ Trạch từ khoảng 547
(historical_limits P07: dị bản Toàn thư); 548 Lý Nam Đế mất (không chọn diễn biến); khoảng 550 Triệu Quang Phục
khôi phục quyền cai trị. Không ghi số quân, không vị trí. Vạch "//" giữa 545 và khoảng 547 vì 546 (Gia Ninh) không đưa lên.
Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P07")
  g.draw(ctx, W, H, t, preset='T13_S12', a=1.0, progress=p)   # progress 0→1: dải, trục, từng mốc, mốc chính, chú thích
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

META = {"id": "GFX_TL_P07", "ten": "Trục năm 544 – khoảng 550 cho P07/T13 (mã tạm)", "kind": "graphic",
        "provisional": True, "presets": ["T13_S12"],
        "scene_presets": {"T13-S12": "T13_S12"},
        "scene_windows": {"T13-S12": [[680, 720, "T13_S12"]]}}

PRESETS = {
    "T13_S12": dict(style="toi", events=[
        dict(y="544", label="Nước Vạn Xuân được lập"),
        dict(y="545", label="Nhà Lương phản công"),
        dict(y="547", pre="khoảng", label="Dạ Trạch – sử ghi Triệu Quang Phục giữ vùng đầm"),
        dict(y="548", label="Lý Nam Đế mất"),
        dict(y="550", pre="khoảng", label="Triệu Quang Phục khôi phục quyền cai trị", state="hl"),
    ], breaks=[1], note="Mốc đặt cách đều, không theo tỉ lệ thời gian"),
}


def draw(ctx, W, H, t=0.0, preset='T13_S12', a=1.0, progress=1.0):
    K.render(ctx, W, H, PRESETS.get(preset, PRESETS['T13_S12']), t=t, a=a, progress=progress)
