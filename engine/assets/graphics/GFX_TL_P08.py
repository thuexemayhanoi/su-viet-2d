# -*- coding: utf-8 -*-
"""GFX_TL_P08 — trục "đầu → cuối thế kỷ VIII" cho phim P08 (mã tạm, chờ mã chính thức trong Excel).

P08-S07, nhịp "Dòng thời gian từ đầu sang cuối thế kỷ VIII" (1500–1536 s). Hai phong trào tách rời:
Mai Thúc Loan ở Hoan Châu (đầu thế kỷ; historical_limits: năm khởi đầu 713 hay 722 chưa quyết, nên ghi cả hai),
"nhiều thập niên sau" Phùng Hưng, Phùng Hải ở Tống Bình (cuối thế kỷ; Toàn thư đặt cuộc vây phủ năm 791 — P08-S10).
Đoạn trục giữa hai mốc nét đứt, không chia vạch năm; vị trí hai mốc chỉ ước lệ đầu/cuối thế kỷ. Không quân số.
Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P08")
  g.draw(ctx, W, H, t, preset='S07', a=1.0, progress=p)   # progress 0→1: dải, trục, từng mốc, mốc chính, chú thích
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

META = {"id": "GFX_TL_P08", "ten": "Trục đầu – cuối thế kỷ VIII cho P08 (mã tạm)", "kind": "graphic",
        "provisional": True, "presets": ["S07"],
        "scene_presets": {"P08-S07": "S07"},
        "scene_windows": {"P08-S07": [[1500, 1536, "S07"]]}}

PRESETS = {
    "S07": dict(style="toi", events=[
        dict(y="713 / 722", x=0.12, side="down", label="Mai Thúc Loan – Hoan Châu",
             chip="năm khởi đầu: nguồn ghi khác nhau", chip_far=True),
        dict(y="791", x=0.88, side="down", state="hl", label="Phùng Hưng, Phùng Hải – Tống Bình",
             chip="Toàn thư ghi năm này", chip_far=True),
    ], bands=[(0, 0, "đầu thế kỷ VIII"), (1, 1, "cuối thế kỷ VIII")], gaps={0: "nhiều thập niên"},
        note="Hai phong trào khác nhau – không gộp làm một cuộc khởi nghĩa"),
}


def draw(ctx, W, H, t=0.0, preset='S07', a=1.0, progress=1.0):
    K.render(ctx, W, H, PRESETS.get(preset, PRESETS['S07']), t=t, a=a, progress=progress)
