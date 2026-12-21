# -*- coding: utf-8 -*-
"""GFX_TL_P17 — dòng thời gian trên tờ giấy cho phim P17 (mã tạm, chờ mã chính thức trong Excel).

Preset:
- "S01" (P17-S01, "Dòng thời gian 1075–1076, nối từ P16", 30–60 s): Khâm Châu, Liêm Châu (tập trước, mờ dần),
  1075–1076 Ung Châu; chip "42 ngày – theo một cách ghi" (lời dẫn S01: một tài liệu của Bảo tàng Lịch sử quốc gia;
  historical_limits: không dựng lịch hằng ngày).
- "S10" (P17-S10, "Cắt sang dòng thời gian kế tiếp", 3030–3060 s): hai chặng đã qua mờ đi, mốc kế 1076–1077
  "kháng chiến trên đất Đại Việt" (lời dẫn P17-S11).
- "S11" (P17-S11, "Khung thành mờ, timeline 1075–1076", 3060–3100 s): 1075–1076, chip "lực lượng Đại Việt trở về"
  (lời dẫn S11). Sau đó MAP_P17 preset "chuyen_tiep" nối tiếp (3100–3260 s).
Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P17")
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

META = {"id": "GFX_TL_P17", "ten": "Dòng thời gian trên giấy cho P17 (mã tạm)", "kind": "graphic",
        "provisional": True, "presets": ["S01", "S10", "S11"],
        "scene_presets": {"P17-S01": "S01", "P17-S10": "S10", "P17-S11": "S11"},
        "scene_windows": {"P17-S01": [[30, 60, "S01"]], "P17-S10": [[3030, 3060, "S10"]],
                          "P17-S11": [[3060, 3100, "S11"]]}}

PRESETS = {
    "S01": dict(style="giay", axis_y=0.30, fs=1.25, title="Chiến dịch 1075–1076", events=[
        dict(y="1075", label="Khâm Châu, Liêm Châu (tập trước)", state="dim", x=0.22, side="down"),
        dict(y="1075–1076", label="Vây Ung Châu", state="hl", x=0.74, side="down",
             chip="42 ngày – theo một cách ghi", chip_far=True),
    ], note="Không dựng lịch từng ngày của cuộc vây thành"),
    "S10": dict(style="giay", axis_y=0.30, fs=1.25, title="Chặng tiếp theo", events=[
        dict(y="1075", label="Khâm Châu, Liêm Châu", state="dim", side="down"),
        dict(y="1075–1076", label="Ung Châu", state="dim", side="down"),
        dict(y="1076–1077", label="Kháng chiến trên đất Đại Việt", state="next", side="down", hl=True),
    ], note="Chương sau: những sự kiện tiếp nối năm 1076 và 1077"),
    "S11": dict(style="giay", axis_y=0.30, fs=1.25, title="Giai đoạn 1075–1076", events=[
        dict(y="1075", label="Khâm Châu, Liêm Châu", x=0.22, side="down"),
        dict(y="1075–1076", label="Ung Châu", state="hl", x=0.74, side="down",
             chip="sau đó lực lượng Đại Việt trở về", chip_far=True),
    ], note="Một phần của cuộc đối đầu dài hơn giữa Đại Việt và nhà Tống"),
}


def draw(ctx, W, H, t=0.0, preset='S01', a=1.0, progress=1.0):
    K.render(ctx, W, H, PRESETS.get(preset, PRESETS['S01']), t=t, a=a, progress=progress)
