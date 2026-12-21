# -*- coding: utf-8 -*-
"""GFX_TL_P16 — dòng thời gian trên tờ giấy cho phim P16 (mã tạm, chờ mã chính thức trong Excel).

Preset:
- "S01" (P16-S01, nhịp "Cận mặt giấy minh họa dòng thời gian", 90–120 s): thập niên 1070 quan hệ Lý–Tống căng thẳng
  (context P16); 1075 phim mở ở Khâm Châu, Liêm Châu (lời dẫn S01).
- "S12" (P16-S12, 2580–2628 s: "Cận ký tự Khâm và Liêm trên dòng thời gian" rồi "Hiện tên tập sau Ung Châu"):
  1075 Khâm Châu, Liêm Châu, rồi "tập sau: Ung Châu" (không ghi năm vì lời dẫn P16 không nêu).
Lời dẫn S01: đường nét ở đây không phải bản đồ hành quân — trục chỉ cho thứ tự.
Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P16")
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

META = {"id": "GFX_TL_P16", "ten": "Dòng thời gian trên giấy cho P16 (mã tạm)", "kind": "graphic",
        "provisional": True, "presets": ["S01", "S12"],
        "scene_presets": {"P16-S01": "S01", "P16-S12": "S12"},
        "scene_windows": {"P16-S01": [[90, 120, "S01"]], "P16-S12": [[2580, 2628, "S12"]]}}

PRESETS = {
    "S01": dict(style="giay", axis_y=0.30, fs=1.25, title="Đại Việt thời Lý và nhà Tống", events=[
        dict(y="1070", pre="thập niên", label="Quan hệ Lý – Tống trở nên căng thẳng", x=0.25, side="down"),
        dict(y="1075", label="Khâm Châu, Liêm Châu", state="hl", x=0.75, side="down"),
    ], note="Trục chỉ cho thứ tự – không phải bản đồ hành quân"),
    "S12": dict(style="giay", axis_y=0.30, fs=1.25, title="Chiến dịch năm 1075", events=[
        dict(y="1075", label="Khâm Châu", side="down"),
        dict(y="1075", label="Liêm Châu", side="down"),
        dict(y=None, label="Tập sau: Ung Châu", state="next", side="down", hl=True),
    ], note="Hai địa danh mở bối cảnh – chưa giải thích toàn bộ diễn biến về sau"),
}


def draw(ctx, W, H, t=0.0, preset='S01', a=1.0, progress=1.0):
    K.render(ctx, W, H, PRESETS.get(preset, PRESETS['S01']), t=t, a=a, progress=progress)
